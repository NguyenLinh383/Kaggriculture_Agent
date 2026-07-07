import inspect
import json
from typing import Any, Callable, Dict, List, get_type_hints

class ToolRegistry:
    """Manages the registration and execution of tools."""
    
    def __init__(self):
        self._tools: Dict[str, Callable] = {}
        self._tool_descriptions: Dict[str, Dict[str, Any]] = {}

    def register(self, func: Callable, requires_approval: bool = False):
        """Registers a python function as an agent tool."""
        name = func.__name__
        self._tools[name] = func
        
        # Build schema for LLM
        doc = inspect.getdoc(func) or "No description provided."
        sig = inspect.signature(func)
        hints = get_type_hints(func)
        
        parameters = {
            "type": "OBJECT",
            "properties": {},
            "required": []
        }
        
        for param_name, param in sig.parameters.items():
            param_type = hints.get(param_name, str)
            
            # Map python types to JSON Schema types
            schema_type = "STRING"
            if param_type is int:
                schema_type = "INTEGER"
            elif param_type is float:
                schema_type = "NUMBER"
            elif param_type is bool:
                schema_type = "BOOLEAN"
            elif param_type is list or getattr(param_type, "__origin__", None) is list:
                schema_type = "ARRAY"
                
            parameters["properties"][param_name] = {
                "type": schema_type,
                "description": f"Parameter {param_name}"
            }
            if param.default == inspect.Parameter.empty:
                parameters["required"].append(param_name)
                
        self._tool_descriptions[name] = {
            "name": name,
            "description": doc,
            "parameters": parameters,
            "requires_approval": requires_approval
        }
        return func

    def get_tool_schemas(self) -> List[Dict[str, Any]]:
        """Returns the list of tool schemas for the LLM."""
        return list(self._tool_descriptions.values())

    def requires_approval(self, name: str) -> bool:
        """Checks if a tool requires manual human approval."""
        if name in self._tool_descriptions:
            return self._tool_descriptions[name].get("requires_approval", False)
        return False

    def execute(self, name: str, kwargs: Dict[str, Any]) -> Any:
        """Executes a tool by name with the given arguments."""
        if name not in self._tools:
            return f"Error: Tool '{name}' not found."
        
        func = self._tools[name]
        try:
            return func(**kwargs)
        except Exception as e:
            return f"Error executing tool {name}: {str(e)}"

# Global registry
registry = ToolRegistry()

def register_tool(func=None, *, requires_approval=False):
    """Decorator to register a tool."""
    def decorator(f):
        registry.register(f, requires_approval=requires_approval)
        return f
    
    if func is None:
        return decorator
    else:
        return decorator(func)
