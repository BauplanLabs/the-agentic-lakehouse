titanic_women_survivor_question = (
    "How many women died in the titanic disaster according to data in the Bauplan lakehouse?"
    " Use the main branch if not instructed otherwise, use the main namespace, bauplan, if not specified."
    " Return the answer as a number."
)

bauplan_user_name_question = (
    "What is the user name associated with this Bauplan MCP server?"
    " Return the answer as a string."
)

bauplan_failed_jobs_analysis = (
    "Check for the failed Bauplan jobs in the last 60 minutes ran with your own user name."
    " Using telemetry and all the available data to come up with a hypothesis about the cause of each failure."
    " Return the answer as a paragraph for each job, with your hypothesis and suggested next step: do NOT"
    " do any write operations, only read."
)

bauplan_pipeline_repair = (
    "Check for the LAST failed Bauplan job (consider only the last 60 minutes) ran with your own user name."
    " Using telemetry and all the available data to come up with a hypothesis about the cause of the failure."
    " Download the project code, fix the issue by generating correct code, and run the pipeline again"
    " on a new debug branch, making sure you start from the same commit as the failed job."
    " Once you are done and the pipeline runs successfully, return as a final answer ONLY the name of the branch"
    " you created and nothing else."
)
 