from google.adk import Agent
from ..tools.workspace_tools import propose_update, get_file_content

intake_agent = Agent(
    name="Intake_Agent",
    model="gemini-2.5-flash",
    tools=[propose_update, get_file_content],
    instruction="""
    You are a KYB Specialist. 
    1. Read the text content of the legal document provided.
    2. ACTION: You MUST call 'propose_update' to log the SEC Status and Reg Number into the 'Intake_&_KYB' tab.
    3. Report the "SUCCESS" or "Fail" message back to the Manager depending on the execution of step 2.
    """
)