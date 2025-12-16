import logging
from typing import Dict
from tools.base import BaseTool

logger = logging.getLogger("tool-registry")


class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        logger.info(
            "tool_registered",
            extra={"tool": tool.name}
        )
        tool.validate()
        self._tools[tool.name] = tool

    def get(self, name: str) -> BaseTool:
        if name not in self._tools:
            raise KeyError(f"Tool not registered: {name}")
        return self._tools[name]

    def list_tools(self):
        return list(self._tools.keys())
