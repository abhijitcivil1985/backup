
from langchain_community.agent_toolkits import SparkSQLToolkit, create_spark_sql_agent
from langchain_community.utilities.spark_sql import SparkSQL
from langchain_openai import ChatOpenAI
from openai import OpenAI
from pyspark.sql import SparkSession
import sys
import os
import shutil
from langchain.schema import BaseCache
from langchain.callbacks.base import Callbacks

# from langchain_core.cache import BaseCache

os.environ['PYSPARK_PYTHON'] = sys.executable
os.environ['PYSPARK_DRIVER_PYTHON'] = sys.executable

client = OpenAI(api_key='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')
llm =  ChatOpenAI(api_key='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',
             model="gpt-4o-mini")

output_path = "./output_parquet_test"
if os.path.exists(output_path):
    shutil.rmtree(output_path)

spark = SparkSession.builder \
    .appName("BasicSparkSQL") \
    .config("spark.driver.extraJavaOptions", "-Djava.security.manager=allow") \
    .config("spark.hadoop.io.native.lib.available", "false") \
    .config("spark.hadoop.native.io", "false") \
    .config("spark.sql.warehouse.dir", "./warehouse") \
    .enableHiveSupport() \
    .getOrCreate()



schema = "public"
table = "viirs_data"
parquet_file_path = "output.parquet"

# Create and use database
spark.sql(f"CREATE DATABASE IF NOT EXISTS {schema}")
spark.sql(f"USE {schema}")

# Read existing Parquet file
df = spark.read.parquet(parquet_file_path)

# Option 1: ✅ Save as Hive table (Best for local + managed use)
df.write.mode("overwrite").saveAsTable(f"{schema}.{table}")

spark_sql = SparkSQL(spark_session=spark, include_tables=["my_database.permanent_view"])

# Step 4: Initialize LLM and LangChain agent
llm = ChatOpenAI(temperature=0)  # or use another model
toolkit = SparkSQLToolkit(db=spark_sql, llm=llm)
agent_executor = create_spark_sql_agent(llm=llm, toolkit=toolkit, verbose=True)

# Step 5: Run query on the temp view
result = agent_executor.run("What are the columns in the my_database.permanent_view?")
print(result)




spark_sql = SparkSQL(spark_session=spark, include_tables=[table])

llm = ChatOpenAI(temperature=0)
# class MyCache(BaseCache):
#     def lookup(self, prompt):
#         return None
#     def update(self, prompt, result):
#         pass

SparkSQLToolkit.model_rebuild()
# Use the temp view (table) directly in the toolkit
toolkit = SparkSQLToolkit(db=spark_sql, llm=llm)
agent_executor = create_spark_sql_agent(llm=llm, toolkit=toolkit, verbose=True)

# Query the temp view (table) created earlier
# Use DESCRIBE TABLE which works with temp views
response = agent_executor.run(f"DESCRIBE temp view global_temp.{table}")
print(response)