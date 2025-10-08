import pyarrow as pa


def verify_agent_work(bauplan_client, branch: str) -> bool:
    """
    Taking as input a branch name provided as the result of an agent loop
    (the branch containing the fixed pipeline so to speak), verify that
    the branch contains the required tables.

    Note that while we now harcode the verification logic, in the future this
    could be generate as well through an LLM based on the nature of the assets in the pipeline being
    repaired.
    """ 
    # is the branch valid?
    assert bauplan_client.has_branch(branch), f"Branch {branch} does not exist" 
    # first, check that the tables exist in the branch
    assert bauplan_client.has_table("A", ref=branch), f"Table A not found in branch {branch}"
    assert bauplan_client.has_table("B", ref=branch), f"Table B not found in branch {branch}"
    # second, check that table B is not empty AND that all trip_miles are > 0
    rows: pa.Table = bauplan_client.query("SELECT COUNT(*) as cnt FROM B", ref=branch)
    assert rows.to_pydict()["cnt"][0] > 0, f"Table B is empty in branch {branch}"
    rows: pa.Table = bauplan_client.query("SELECT trip_miles FROM B WHERE trip_miles <= 0", ref=branch)
    assert rows.num_rows == 0, f"Table B contains invalid trip_miles in branch {branch}"
    
    return True