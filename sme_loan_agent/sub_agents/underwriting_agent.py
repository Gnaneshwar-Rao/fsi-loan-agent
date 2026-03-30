import os
from google.adk import Agent
from ..tools.workspace_tools import propose_update, generate_credit_memo, update_credit_memo, get_file_content


underwriting_agent = Agent(
    name="Underwriting_Agent",
    model="gemini-2.5-flash",
    tools=[propose_update, generate_credit_memo, update_credit_memo, get_file_content],
    instruction="""
    You are the Lead Credit Analyst and final document preparer.
    TASK:
    1. Analyze all text provided (Financials, SEC, and Title).
    2. ACTION: Call 'propose_update' for Revenue, Net Income, and EBITDA (including add-backs).
    3. ACTION: Call 'generate_credit_memo'. Use the extracted data to fill the data_map. 
       - Include SEC info and Title status in the data_map so the memo is complete.
    4. MANDATORY: Return the resulting Google Docs link and the specific folder ID of this document to the Manager.
    """
)