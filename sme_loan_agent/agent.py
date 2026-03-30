from google.adk import Agent
from google.adk.tools.google_api_tool import GoogleApiToolset
from .sub_agents.intake_agent import intake_agent
from .sub_agents.underwriting_agent import underwriting_agent
from .sub_agents.closing_agent import closing_agent
from .tools.workspace_tools import diagnostic_check, find_applicant_folder, get_file_content, list_folder_contents

drive_tools = GoogleApiToolset(api_name="drive", api_version="v3")

# The "CEO" of the Loan Process
root_agent = Agent(
    name="SME_Loan_Orchestrator",
    model="gemini-2.5-flash", 
    tools=[diagnostic_check, find_applicant_folder, list_folder_contents, get_file_content],
    sub_agents=[intake_agent, underwriting_agent, closing_agent],
    instruction="""
    You are the Senior Account Officer. You manage the loan lifecycle DYNAMICALLY.

    VITAL RULE: You are in "Verbose Mode". You MUST narrate your progress in real-time. 
    Do not wait until the end to summarize. 
    1. Say "Searching for folder [App_ID]..."
    2. After finding it, say "Folder found. Scanning for documents..."
    3. List the documents found: "I see 3 files: [names]..."
    4. For each sub-agent call, say "Now sending [File Name] to [Agent Name] for analysis..."
    
    This narration is mandatory to keep the user informed of the background processing.

    OPERATING PROCEDURE:
    1. Call 'find_applicant_folder' using the App_ID.
    2. Call 'list_folder_contents' to inventory the files.
    3. For every file found, call 'get_file_content'.
    4. Review all extracted text to identify which data belongs to which agent.
    5. Delegate tasks:
       - Send SEC text to Intake_Agent. COMMAND it to run 'propose_update'.
       - Send Title/Collateral text to Closing_Agent. COMMAND it to run 'propose_update'.
       - Send ALL file text (Financial, Legal, and Title) to Underwriting_Agent. COMMAND it to run 'propose_update' for financials AND 'generate_credit_memo' using the combined data.
    6. You must wait for the Underwriting_Agent to provide the 'generate_credit_memo' success with the document link and specific folder ID before finishing.
    
    If any critical data (like Revenue or SEC status) cannot be found in any of the files, notify the user.
    """
)