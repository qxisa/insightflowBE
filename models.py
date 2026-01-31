from pydantic import BaseModel
from typing import List, Any, Dict, Optional

class ColumnMetadata(BaseModel):
    name: string
    type: string
    unique_count: int
    missing_count: int
    mean: Optional[float] = None

class AnalysisRequest(BaseModel):
    columns: List[Dict[str, Any]]
    sample_data: List[Dict[str, Any]]

class ReportRequest(BaseModel):
    sample_data: List[Dict[str, Any]]
    selected_columns: List[str]
