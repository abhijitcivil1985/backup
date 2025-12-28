# Spatial RAG Pipeline with GIS + Knowledge Graph + FAISS + LangChain

# === Step 0: Install required packages ===
# pip install geopandas shapely langchain openai faiss-cpu tiktoken PyPDF2
# pip install networkx transformers sentence-transformers

# === Step 1: GIS Spatial Filtering ===
import geopandas as gpd
from shapely.geometry import Point

# Load equipment data (GeoJSON with SAP_ID, Type, Line, geometry)
gdf = gpd.read_file("equipment.geojson")
kolkata_pt = gpd.GeoSeries([Point(88.3639, 22.5726)], crs="EPSG:4326").to_crs("EPSG:3857")
buffer = kolkata_pt.buffer(10000).to_crs("EPSG:4326")
filtered = gdf[gdf.geometry.within(buffer.iloc[0])]
sap_ids = filtered["SAP_ID"].tolist()

# === Step 2: Build Knowledge Graph (using NetworkX) ===
import networkx as nx

G = nx.MultiDiGraph()
# Sample data
G.add_node("EQ001", label="Equipment", line="L1")
G.add_node("Issue001", label="Issue", type="Leakage", date="2024-11-01", severity="High")
G.add_node("Doc001", label="Document", file="report_EQ001.pdf")
# Relations
G.add_edge("Issue001", "EQ001", relation="AFFECTS")
G.add_edge("Doc001", "Issue001", relation="DESCRIBES")

def get_related_docs(sap_ids, line=None, after="2024-01-01"):
    relevant_docs = []
    for sap_id in sap_ids:
        if G.nodes[sap_id].get("line") != line:
            continue
        for issue, _, rel in G.in_edges(sap_id, data=True):
            if rel["relation"] == "AFFECTS" and G.nodes[issue].get("date", "2000-01-01") >= after:
                for doc, _, rel2 in G.in_edges(issue, data=True):
                    if rel2["relation"] == "DESCRIBES":
                        relevant_docs.append(G.nodes[doc]["file"])
    return list(set(relevant_docs))

# === Step 3: Load PDFs → Chunk → Embed → FAISS ===
from langchain.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import FAISS

embedding_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
all_chunks = []

pdf_files = get_related_docs(sap_ids, line="L1")
for pdf_file in pdf_files:
    loader = PyPDFLoader(f"./docs/{pdf_file}")
    docs = loader.load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(docs)
    for chunk in chunks:
        chunk.metadata["sap_id"] = pdf_file.split("_")[1].replace(".pdf", "")
    all_chunks.extend(chunks)

db = FAISS.from_documents(all_chunks, embedding_model)

# === Step 4: RAG QA with LangChain ===
from langchain.chains import RetrievalQA
from langchain.chat_models import ChatOpenAI

retriever = db.as_retriever(search_kwargs={"k": 5})
qa_chain = RetrievalQA.from_chain_type(
    llm=ChatOpenAI(model="gpt-4"),
    retriever=retriever,
    chain_type="stuff"
)

query = "What high-severity issues occurred near Kolkata on line L1?"
answer = qa_chain.run(query)
print("\nAnswer:\n", answer)
