import pandas as pd
import numpy as np
import io
import json

def analyze_dataset(file_content: bytes, filename: str) -> dict:
    """ Analyzes the given dataset file and returns statistical metrics and schema. """
    try:
        # Load dataset based on file extension
        if filename.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(file_content))
        elif filename.endswith(".xlsx") or filename.endswith(".xls"):
            df = pd.read_excel(io.BytesIO(file_content))
        elif filename.endswith(".json"):
            df = pd.read_json(io.BytesIO(file_content))
        else:
            raise ValueError("Unsupported file format. Please upload CSV, Excel, or JSON.")
        
        return extract_schema(df, filename)
        
    except Exception as e:
        raise ValueError(f"Failed to analyze dataset: {str(e)}")

def extract_schema(df: pd.DataFrame, filename: str) -> dict:
    """ Extracts the schema and descriptive statistics from a pandas DataFrame. """
    
    # Basic dataset level info
    num_rows, num_cols = df.shape
    duplicates = int(df.duplicated().sum())
    total_missing = int(df.isnull().sum().sum())
    
    schema = {}
    
    # Column level info
    for col in df.columns:
        col_type = str(df[col].dtype)
        unique_count = int(df[col].nunique())
        missing_count = int(df[col].isnull().sum())
        missing_pct = round((missing_count / num_rows) * 100, 2) if num_rows > 0 else 0
        
        # Categorize column
        if pd.api.types.is_numeric_dtype(df[col]):
            kind = "numerical"
            metrics = {
                "min": float(df[col].min()) if not np.isnan(df[col].min()) else None,
                "max": float(df[col].max()) if not np.isnan(df[col].max()) else None,
                "mean": float(df[col].mean()) if not np.isnan(df[col].mean()) else None,
                "median": float(df[col].median()) if not np.isnan(df[col].median()) else None,
                "std": float(df[col].std()) if not np.isnan(df[col].std()) else None
            }
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            kind = "datetime"
            metrics = {
                "min": str(df[col].min()),
                "max": str(df[col].max())
            }
        else:
            kind = "categorical"
            # Get top 5 frequent categories
            value_counts = df[col].value_counts().head(5).to_dict()
            metrics = {
                "top_values": {str(k): int(v) for k, v in value_counts.items()}
            }
            
        schema[col] = {
            "type": col_type,
            "kind": kind,
            "unique_count": unique_count,
            "missing_count": missing_count,
            "missing_percentage": missing_pct,
            "metrics": metrics
        }
        
    result = {
        "filename": filename,
        "metrics": {
            "rows": num_rows,
            "columns": num_cols,
            "duplicates": duplicates,
            "total_missing": total_missing,
        },
        "schema": schema
    }
    
    return result
