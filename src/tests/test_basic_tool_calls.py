import sys
import os
import bauplan
from dotenv import load_dotenv

# Add parent directory to path to find modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from smol_react_bauplan import agent_loop
from queries import (
    titanic_women_survivor_question,
    bauplan_user_name_question,
    bauplan_failed_jobs_analysis,
)
from model_utils import create_model, get_server_params
from launch_agent import initialize_pipeline
from prompts import bauplan_agent_system_prompt

# read environment variables in
load_dotenv()


def verify_titanic_response(final_answer, tool_calls):
    """Verify the agent response for titanic query"""
    # Handle both string and integer final answers
    if isinstance(final_answer, int):
        assert final_answer == 81, f"Expected 81 in final answer, got: {final_answer}"
    else:
        assert "81" in str(final_answer), (
            f"Expected '81' in final answer, got: {final_answer}"
        )

    list_tables_found = False
    run_query_found = False
    get_instructions_found = False

    for call in tool_calls:
        tool_name = call["tool"]
        arguments = call["kwargs"]
        # if we are listing tables in main, that is correct
        if tool_name == "list_tables" and arguments.get("ref", None) == "main":
            list_tables_found = True
        # if we are getting instructions, that is correct
        elif tool_name == "get_instructions":
            get_instructions_found = True
        # if we are running a query in main filtering for women and dead people, that is correct
        elif (
            tool_name == "run_query"
            and arguments.get("ref", None) == "main"
            and "query" in arguments
        ):
            # normalize the query case just to be sure
            query = arguments["query"].lower()
            if "sex = 'female'" in query and "survived = 0" in query:
                run_query_found = True

    assert list_tables_found, (
        f"Expected list_tables with ref=main, tool_calls: {tool_calls}"
    )
    assert run_query_found, (
        f"Expected run_query with ref=main and correct query conditions, tool_calls: {tool_calls}"
    )
    assert get_instructions_found, (
        f"Expected get_instructions call, tool_calls: {tool_calls}"
    )


def verify_username_response(final_answer, tool_calls, expected_username):
    """Verify the agent response for username query"""
    # Handle both string and non-string final answers
    answer_str = str(final_answer).strip()
    assert expected_username in answer_str, (
        f"Expected '{expected_username}' in final answer, got: {final_answer}"
    )

    tool_called = [t["tool"] for t in tool_calls]
    assert "get_user_info" in tool_called, (
        f"Expected get_user_info in tool_calls, got: {tool_calls}"
    )


def verify_failed_jobs_response(final_answer, tool_calls):
    """Verify the agent response for failed jobs analysis query"""
    # Check that required tools were called
    tool_names = [t["tool"] for t in tool_calls]

    assert "list_jobs" in tool_names, (
        f"Expected list_jobs in tool_calls, got: {tool_names}"
    )
    assert "get_job" in tool_names, f"Expected get_job in tool_calls, got: {tool_names}"


def test_run_agent_username_query_claude():
    """Test the run_agent function with Claude model for username query."""

    model = create_model("claudeagent")
    server_params = get_server_params("claudeagent")
    expected_username = "claudeagent"
    final_query = bauplan_agent_system_prompt + "\n\n" + bauplan_user_name_question
    final_answer, tool_calls, total_tokens = agent_loop(model, server_params, final_query)
    assert total_tokens > 0, "Expected total_tokens to be greater than 0"
    verify_username_response(final_answer, tool_calls, expected_username)

    return None


def test_run_agent_titanic_query_claude():
    """Test the run_agent function with Claude model for titanic query."""

    model = create_model("claudeagent")
    server_params = get_server_params("claudeagent")
    
    final_query = (
        bauplan_agent_system_prompt + "\n\n" + titanic_women_survivor_question
    )
    final_answer, tool_calls, total_tokens = agent_loop(model, server_params, final_query)
    assert total_tokens > 0, "Expected total_tokens to be greater than 0"
    verify_titanic_response(final_answer, tool_calls)

    return None


def test_run_agent_failed_jobs_query_claude():
    """Test the run_agent function with Claude model for failed jobs analysis query."""

    model = create_model("claudeagent")
    server_params = get_server_params("claudeagent")
    bauplan_client = bauplan.Client(profile="claudeagent")
    initialize_pipeline(bauplan_client)
    final_query = (
        bauplan_agent_system_prompt + "\n\n" + bauplan_failed_jobs_analysis
    )
    final_answer, tool_calls, total_tokens = agent_loop(model, server_params, final_query)
    assert total_tokens > 0, "Expected total_tokens to be greater than 0"
    verify_failed_jobs_response(final_answer, tool_calls)

    return None
