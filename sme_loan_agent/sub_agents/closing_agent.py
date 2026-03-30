from google.adk import Agent
from ..tools.workspace_tools import propose_update, get_file_content # Added get_file_content

closing_agent = Agent(
    name="Compliance_Closing_Specialist",
    model="gemini-2.5-flash",
    tools=[propose_update, get_file_content],
    instruction="""
    You verify collateral.
    1. Read the title document text provided.
    2. ACTION: Call 'propose_update' to update the collateral checklist in the CRM.
    3. Confirm to the Manager once the update is successful.
    """
)