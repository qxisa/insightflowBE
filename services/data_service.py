import pandas as pd
from fastapi import UploadFile
import io

async def process_file_upload(file: UploadFile):
    """
    Reads the uploaded file into a Pandas DataFrame and extracts metadata.
    """
    contents = await file.read()
    
    # Determine loader based on extension
    if file.filename.endswith('.csv'):
        df = pd.read_csv(io.BytesIO(contents))
    else:
        df = pd.read_excel(io.BytesIO(contents))
    
    # Handle NaN values for JSON serialization
    df = df.fillna("") 
    
    # Analyze columns
    columns_info = []
    for col in df.columns:
        # Basic stats
        unique_count = df[col].nunique()
        missing_count = int(df[col].isna().sum() + (df[col] == "").sum()) # Check standard NaN and empty strings
        
        # Determine simple type
        dtype = str(df[col].dtype)
        simple_type = "string"
        if "int" in dtype or "float" in dtype:
            simple_type = "number"
        elif "bool" in dtype:
            simple_type = "boolean"
        elif "datetime" in dtype:
            simple_type = "date"
            
        col_data = {
            "name": col,
            "type": simple_type,
            "uniqueValues": unique_count,
            "missingValues": missing_count,
            "sample": df[col].head(5).tolist()
        }
        
        # Add numeric stats if applicable
        if simple_type == "number":
            numeric_series = pd.to_numeric(df[col], errors='coerce')
            col_data["min"] = float(numeric_series.min()) if not numeric_series.empty else 0
            col_data["max"] = float(numeric_series.max()) if not numeric_series.empty else 0
            col_data["mean"] = float(numeric_series.mean()) if not numeric_series.empty else 0
            
        columns_info.append(col_data)

    return {
        "filename": file.filename,
        "rowCount": len(df),
        "columns": columns_info,
        "preview": df.head(10).to_dict(orient="records")
    }
