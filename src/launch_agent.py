import os
from dotenv import load_dotenv
import bauplan
import time
from datetime import datetime
from verifier import verify_agent_work
from pathlib import Path
from model_utils import create_model, get_server_params
from queries import bauplan_pipeline_repair as _query
from prompts import bauplan_agent_system_prompt
from smol_react_bauplan import agent_loop

# read environment variables in
load_dotenv()


def initialize_pipeline(bauplan_client):
    """Run the pipeline once to have a failed job to repair"""
    print("\n" + "=" * 60)
    print("Run a pipeline to have a failed job to repair")
    print("=" * 60 + "\n")
    user_name = bauplan_client.info().user.username
    branch_name = f"{user_name}.ieee"
    # first create a claudeagent.ieee - delete if exists so we start from main again
    if bauplan_client.has_branch(branch_name):
        bauplan_client.delete_branch(branch_name)

    branch = bauplan_client.create_branch(branch_name, from_ref="main")
    path = Path(__file__).parent.absolute()
    run_state = bauplan_client.run(
        project_dir=os.path.join(path, "bpln_pipeline"), 
        dry_run=True, 
        cache="off", 
        ref=branch_name
    )
    # the pipeline should fail because of an intentional syntax error
    assert run_state.job_status != "SUCCESS", f"Got: {run_state.job_status}"
    print("\n" + "=" * 60)
    print("Pipeline initialization complete")
    print("=" * 60 + "\n")
    # sleep a bit
    time.sleep(5)
    return


def run_agent(model: str, query: str):
    """Run the agents"""
    # Create the model
    model_instance = create_model(model)
    # Get MCP server parameters
    server_params = get_server_params(model)
    # Pre-pend bauplan-specific instructions
    final_query = bauplan_agent_system_prompt + "\n\n" + query
    # Run the agent
    result, tool_calls, total_tokens = agent_loop(model_instance, server_params, final_query)
    
    return result, tool_calls, total_tokens


def main(
    profile: str,
    query: str,
    verbose: bool = True,
):
    bauplan_client = bauplan.Client(profile=profile)
    print("\n" + "=" * 60)
    print(f"Running Bauplan agent with model {profile} at {datetime.now()}")
    print("=" * 60 + "\n")
    # run the pipeline to have a failed job to repair
    initialize_pipeline(bauplan_client)
    # run the agent
    result, tool_calls, total_tokens = run_agent(model=profile, query=query)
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
        print(f"Total tokens used: {total_tokens}")
        print("=" * 60)
    # now, do the proof-checking - pass the result (which should be a valid branch name)
    # to the verifier and if it passes, we are good to merge the branch!
    is_verified = False
    try:
        is_verified = verify_agent_work(
            bauplan_client=bauplan_client, branch=result
        )
    except AssertionError as e:
        print(f"Verification failed: {e}")
    finally:
        if is_verified:
            print(f"Verification successful, merging {result} into main")
            bauplan_client.merge_branch(source_ref=result, into_branch='main')
        else:
            print("Verification failed, not merging")
    # now we are done, say goodbye
    print("\n" + "=" * 60)
    print(f"Agent run complete at {datetime.now()}")
    print("See you, agentic cowboy!")
    print("=" * 60 + "\n")
    
    return


if __name__ == "__main__":
    # Set up argument parser
    import argparse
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
        help="User request to trigger the agent, default to pipeline repair query",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        default=True,
        help="Enable verbose output with tool call tracing",
    )
    args = parser.parse_args()
    main(
        profile=args.profile,
        query=args.query,
        verbose=args.verbose,
    )
    