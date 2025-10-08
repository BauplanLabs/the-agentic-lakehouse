import os
from dotenv import load_dotenv
import bauplan
import argparse
from pathlib import Path
from model_utils import create_model, get_server_params
from queries import (
    # bauplan_user_name_question,
    # bauplan_failed_jobs_analysis
    bauplan_pipeline_repair as _query
)
from prompts import bauplan_agent_system_prompt
from smol_react_bauplan import agent_loop

# read environment variables in
load_dotenv()


def initialize_pipeline(bauplan_profile: str):
    print("\n" + "=" * 60)
    print("Initializing pipeline for test profiles")
    print("=" * 60 + "\n")
    bauplan_client = bauplan.Client(profile=bauplan_profile)
    path = Path(__file__).parent.absolute()
    run_state = bauplan_client.run(
        project_dir=os.path.join(path, "bpln_pipeline"), dry_run=True, cache="off"
    )
    # the pipeline should fail because of an intentional syntax error
    assert run_state.job_status != "SUCCESS", f"Got: {run_state.job_status}"
    print("\n" + "=" * 60)
    print("Pipeline initialization complete")
    print("=" * 60 + "\n")


def run_agent(model: str, query: str, verbose: bool):
    """Run the agent and send results to Slack

    Args:
        model: Model name to use
        query: Query to run
        verbose: Enable verbose output
    """
    # Create the model
    model_instance = create_model(model)
    # Get MCP server parameters
    server_params = get_server_params(model)
    # Pre-pend bauplan-specific instructions
    final_query = bauplan_agent_system_prompt + "\n\n" + query
    # Run the agent
    result, tool_calls = agent_loop(model_instance, server_params, final_query, verbose)

    if verbose:
        print(f"RESULT: {result}")
        print("\n" + "=" * 60)
        print("CHRONOLOGICAL TOOL CALL REPLAY:")
        print("=" * 60)
        for i, call in enumerate(tool_calls, 1):
            print(f"\n[{i}] {call['timestamp']}")
            print(f"    Tool: {call['tool']}")
            print(f"    Args: {call['kwargs']}")
        print("\n" + "=" * 60)
        print(f"Total tool calls: {len(tool_calls)}")
        print("=" * 60)

    return result, tool_calls


if __name__ == "__main__":
    # Set up argument parser
    parser = argparse.ArgumentParser(
        description="Trigger Bauplan agent in direct or indirect mode"
    )
    parser.add_argument(
        "--profile",
        type=str,
        choices=["claudeagent", "gptagent"],
        default="claudeagent",
        help="Profile to use for the agent, determines both the model and Bauplan user",
    )
    parser.add_argument(
        "--query",
        type=str,
        default=_query,
        help="Query to run on the agent",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        default=True,
        help="Enable verbose output with tool call tracing",
    )
    args = parser.parse_args()
    # run the pipeline to have a failed job to repair
    initialize_pipeline(bauplan_profile=args.profile)
    # run the agent
    result, tool_calls = run_agent(model=args.model, query=args.query, verbose=args.verbose)