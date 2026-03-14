import requests
import io
import pandas as pd
import json

df = pd.DataFrame({"A": [1, 2, 3], "B": ["a", "b", "c"]})
csv_buffer = io.BytesIO()
df.to_csv(csv_buffer, index=False)
csv_buffer.seek(0)

# Test 1: Analyze
files = {'file': ('test.csv', csv_buffer, 'text/csv')}
response = requests.post("http://localhost:8000/api/analyze", files=files)
print("Analyze Status:", response.status_code)
analysis_data = response.json()
print("Analyze Response Keys:", analysis_data.keys())

# Test 2: Generate Docs
response2 = requests.post("http://localhost:8000/api/generate-docs", json=analysis_data)
print("Generate Status:", response2.status_code)
if response2.status_code != 200:
    print("Generate Error:", response2.text)
else:
    docs = response2.json()
    print("Generate Docs Keys:", docs.keys())
