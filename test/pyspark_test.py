
import pyspark
from pyspark.sql import SparkSession
import sys
import os
import shutil


# from langchain_core.cache import BaseCache

os.environ['PYSPARK_PYTHON'] = sys.executable
os.environ['PYSPARK_DRIVER_PYTHON'] = sys.executable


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


output_path = "output_parquet_test"
parquet_file_path = "output.parquet"
table = "viirs_data"

df = spark.read.parquet(parquet_file_path)


df.write.mode("overwrite").saveAsTable(table)



# Show data
spark.table(table).show()