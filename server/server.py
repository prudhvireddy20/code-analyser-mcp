import logging
from pathlib import Path
from fastapi import FastAPI, HTTPException

from registry.tool_registry import ToolRegistry
from tools.semgrep import SemgrepTool
from models.scan_models import ScanRequest, ScanResponse
from utils.filesystem import validate_source_path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mcp-server")

app = FastAPI(title="MCP Vulnerability Scanner")

registry = ToolRegistry()
registry.register(SemgrepTool())


@app.post("/scan", response_model=ScanResponse)
def scan(req: ScanRequest):
    try:
        tool = registry.get(req.tool_name)
    except KeyError:
        raise HTTPException(status_code=400, detail="Unknown tool")

    source_path = Path(validate_source_path(req.source_path))

    try:
        result = tool.run(
            source_path=source_path,
            output_path=source_path,
            options=req.options
        )

        return ScanResponse(
            scan_id=req.scan_id,
            tool_name=req.tool_name,
            status="completed",
            output_file=str(result["output_file"]),
            findings_count=result["findings_count"],
            execution_time=result["execution_time"]
        )

    except Exception as e:
        logger.exception("scan_failed")
        return ScanResponse(
            scan_id=req.scan_id,
            tool_name=req.tool_name,
            status="failed",
            output_file=None,
            findings_count=0,
            execution_time=0.0
        )
