from llama_index.core import VectorStoreIndex, Document, Settings
from llama_index.llms.openai import OpenAI
import re

# ✅ Step 1: Configure LLM using Settings
Settings.llm = OpenAI(temperature=0.0)

# ✅ Step 2: Add Text as a Document
text = """
My name is John Doe, my email is john.doe@example.com, 
and my phone number is (555) 123-4567. I live at 123 Main St. 
My date of birth is 1990-05-15.
"""

# ✅ Step 3: Create Document and Index
documents = [Document(text=text)]
index = VectorStoreIndex.from_documents(documents)
query_engine = index.as_query_engine()

# ✅ Step 4: Perform PII Extraction Query
query_str = """
Extract all Personally Identifiable Information (PII) entities 
including names, emails, phone numbers, addresses, and dates. 
Return the results in the format:
- PERSON: <value>
- EMAIL: <value>
- PHONE: <value>
- ADDRESS: <value>
- DATE: <value>
"""
query_result = query_engine.query(query_str)

# ✅ Step 5: Parse the LLM Result into a Dictionary
def extract_pii_from_response(response):
    """
    Extract PII entities from the LLM response and store them in a dictionary.
    """
    pii_dict = {}
    lines = response.response.split("\n")
    
    for line in lines:
        if ": " in line:
            key, value = line.split(": ", 1)
            key = key.strip().upper()
            value = value.strip()
            if key in ["PERSON", "EMAIL", "PHONE", "ADDRESS", "DATE"]:
                pii_dict[key] = value

    return pii_dict

pii_entities = extract_pii_from_response(query_result)

# ✅ Step 6: Mask PII Data
def mask_pii(text, pii_dict):
    """
    Mask detected PII in the text with placeholders.
    """
    for key, value in pii_dict.items():
        placeholder = f"<{key}>"
        text = re.sub(re.escape(value), placeholder, text)

    return text

# ✅ Step 7: Apply Masking
masked_text = mask_pii(text, pii_entities)

# ✅ Step 8: Display Results
print("\n🔍 Original Text:\n", text)
print("\n🛡️ Masked Text:\n", masked_text)
print("\n🔎 Detected PII Entities:", pii_entities)
