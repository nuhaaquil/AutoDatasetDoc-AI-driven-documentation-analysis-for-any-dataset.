import os
from services.ai_generator import generate_documentation
data = {"metrics": {"rows": 10, "columns": 2, "duplicates": 0, "total_missing": 0}, "schema": {"A": {"type": "int64", "kind": "numerical", "unique_count": 10, "missing_count": 0, "missing_percentage": 0, "metrics": {"min": 1, "max": 10, "mean": 5.5, "median": 5.5, "std": 3.0}}}}
try:
    print(generate_documentation(data))
except Exception as e:
    print("Error:", e)
