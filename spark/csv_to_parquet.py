import pandas as pd

# Replace with your CSV file path
csv_file = r'C:\Personal\Study\Data Analytics\AI\GENAI\California_Fire_Incidents.csv'

# Replace with your desired Parquet file path
parquet_file = 'your_file.parquet'

# Read CSV file into a DataFrame
df = pd.read_csv(csv_file)

# Convert and save as a Parquet file
df.to_parquet(parquet_file, engine='pyarrow', index=False)

print(f"CSV file '{csv_file}' has been converted to Parquet format as '{parquet_file}'.")
