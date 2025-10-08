import types
import functools
from datetime import datetime
from typing import List, Dict, Any
from smolagents import ToolCollection, CodeAgent, LiteLLMModel, Tool


def has_method(obj, name: str) -> bool:
    """Return True if obj has a callable attribute with the given name."""
    return callable(getattr(obj, name, None))


def create_logging_wrapper(obj, tool_calls_list: List[Dict[str, Any]]):
    """Create a logging wrapper for a tool's forward method.

    Args:
        obj: The tool object to wrap
        tool_calls_list: List to append tool call info to
    """
    original = obj.forward  # bound method; capture now to avoid recursion

    # Avoid double-wrapping
    if getattr(original, "__printed_wrap__", False):
        return

    @functools.wraps(original)
    def wrapper(*args, **kwargs):
        tool_name = getattr(obj, "name", "<no-name>")
        timestamp = datetime.now().isoformat()

        # Add to the provided tracking list
        tool_calls_list.append(
            {
                "timestamp": timestamp,
                "tool": tool_name,
                "kwargs": kwargs.copy(),  # Make a copy to avoid reference issues
            }
        )

        # Print immediately as before
        print(f"TOOL {tool_name}")
        print(f"  kwargs: {kwargs}")

        # Call original method
        return original(**kwargs)

    wrapper.__printed_wrap__ = True
    # Rebind wrapper to THIS instance only
    obj.forward = types.MethodType(wrapper, obj)


def agent_loop(
    model: LiteLLMModel, server_params: dict, query: str, verbose: bool = False
):
    """Run the agent loop with the given model and query

    Args:
        model: The LiteLLM model to use
        server_params: MCP server parameters
        query: The query to run
        verbose: Enable verbose output

    Returns:
        tuple: (result, tool_calls) - the agent result and list of tool calls
    """
    # Create list to track tool calls for this run
    tool_calls: List[Dict[str, Any]] = []

    mcp_server = {"url": server_params["url"], "transport": server_params["transport"]}
    # Load Bauplan tools and create agent
    with ToolCollection.from_mcp(mcp_server, trust_remote_code=True) as tc:
        my_tool_list = [*tc.tools]
        assert all(
            [isinstance(t, Tool) and has_method(t, "forward") for t in my_tool_list]
        )
        for t in my_tool_list:
            create_logging_wrapper(t, tool_calls)

        agent = CodeAgent(
            tools=my_tool_list,
            add_base_tools=False,
            model=model,
            additional_authorized_imports=["json"],
        )
        result = agent.run(query)

        return result, tool_calls

