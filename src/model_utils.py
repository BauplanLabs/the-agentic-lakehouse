import os
from smolagents import LiteLLMModel


def create_model(model_name: str) -> LiteLLMModel:
    """Create a LiteLLMModel instance based on the model name"""

    # Map model names to their configurations
    model_configs = {
        "gptagent": {
            "model_id": "gpt-5-mini",
            "api_key": os.getenv("OPENAI_API_KEY"),
        },
        "claudeagent": {
            "model_id": "claude-sonnet-4-5-20250929",
            "api_key": os.getenv("ANTHROPIC_API_KEY"),
        },
    }

    if model_name not in model_configs:
        raise ValueError(
            f"Unknown model: {model_name}. Available models: {', '.join(model_configs.keys())}"
        )

    config = model_configs[model_name]
    print(f"Using model: {model_name}")
    return LiteLLMModel(**config)


def get_server_params(model_name: str) -> dict:
    """Get the server parameters for the specified model"""
    # we only use streamable http, and assume local MCP server running
    # we parametrize the port based on the model
    mcp_transport = "streamable-http"
    model_to_params = {
        "gptagent": {
            "url": "http://localhost:8000/mcp",
            "transport": mcp_transport,
            "bpln_user": "gptagent",
        },
        "claudeagent": {
            "url": "http://localhost:8000/mcp",
            "transport": mcp_transport,
            "bpln_user": "claudeagent",
        },
    }
    assert model_name in model_to_params, (
        f"Unknown model for server params: {model_name}"
    )

    return model_to_params[model_name]
