from pydantic import BaseModel, Field
from typing import Dict, Optional
from uuid import UUID


class ScanRequest(BaseModel):
    scan_id: UUID
    tool_name: str = Field(..., example="semgrep")
    source_path: str
    options: Optional[Dict] = None


class ScanResponse(BaseModel):
    scan_id: UUID
    tool_name: str
    status: str
    output_file: Optional[str]
    findings_count: int
    execution_time: float
