from typing import Dict, Type
from app.core.agents.tools.base import Tool
from app.core.agents.tools.basic_tools import (
    SearchFileTool,
    ReadFileTool,
    EditFileTool,
    RunTestTool
)


class ToolRegistry:
    """Registry for available tools"""
    
    _tools: Dict[str, Type[Tool]] = {
        "search_file": SearchFileTool,
        "read_file": ReadFileTool,
        "edit_file": EditFileTool,
        "run_test": RunTestTool,
    }
    
    @classmethod
    def get_tool(cls, tool_name: str) -> Tool:
        """Get tool instance by name"""
        if tool_name not in cls._tools:
            raise ValueError(f"Unknown tool: {tool_name}")
        return cls._tools[tool_name]()
    
    @classmethod
    def get_tools(cls, tool_names: list[str]) -> list[Tool]:
        """Get multiple tool instances"""
        return [cls.get_tool(name) for name in tool_names]
    
    @classmethod
    def list_tools(cls) -> list[str]:
        """List available tool names"""
        return list(cls._tools.keys())
    
    @classmethod
    def register_tool(cls, tool_class: Type[Tool]):
        """Register a new tool"""
        tool_instance = tool_class()
        cls._tools[tool_instance.name] = tool_class


__all__ = ["ToolRegistry", "Tool"]
