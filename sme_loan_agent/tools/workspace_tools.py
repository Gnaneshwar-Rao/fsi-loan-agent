import os
from googleapiclient.discovery import build
from google.oauth2 import service_account
from dotenv import load_dotenv
from datetime import datetime
import google.auth
from google.auth.transport.requests import Request
import io
import fitz

load_dotenv()

SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/documents',
    'https://www.googleapis.com/auth/drive' # Use 'drive' (full), not 'drive.file' or 'drive.readonly'
]

# SERVICE_ACCOUNT_FILE = 'service_account.json'
def get_creds(scopes):
    creds, project = google.auth.default(scopes=scopes)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
    return creds

CRM_SPREADSHEET_ID = os.getenv("CRM_SPREADSHEET_ID")
MEMO_TEMPLATE_ID = os.getenv("MEMO_TEMPLATE_ID")
APPLICANTS_ROOT_ID=os.getenv("APPLICANTS_ROOT_ID")


def find_applicant_folder(app_id: str):
    try:
        creds = get_creds(SCOPES)
        service = build('drive', 'v3', credentials=creds)
        query = f"name = '{app_id}' and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
        results = service.files().list(q=query, spaces='drive', fields="files(id, name)", supportsAllDrives=True, includeItemsFromAllDrives=True).execute()
        folders = results.get('files', [])
        if not folders: return f"NOT_FOUND: No folder for {app_id}"
        return f"FOUND: {folders[0]['name']} (ID: {folders[0]['id']})"
    except Exception as e: return f"ERROR: {str(e)}"

def list_folder_contents(folder_id: str):
    """Returns a string list of all file IDs and Names in the folder."""
    try:
        creds = get_creds(SCOPES)
        service = build('drive', 'v3', credentials=creds)
        # Added supportsAllDrives for Shared Drive compatibility
        results = service.files().list(
            q=f"'{folder_id}' in parents and trashed = false", 
            fields="files(id, name)",
            supportsAllDrives=True,
            includeItemsFromAllDrives=True
        ).execute()
        files = results.get('files', [])
        if not files:
            return "No files found in this folder."
        
        output = "FILES_IN_FOLDER:\n"
        for f in files:
            output += f"- Name: {f['name']} | ID: {f['id']}\n"
        return output
    except Exception as e: 
        return f"ERROR: {str(e)}"

def get_file_content(file_id: str):
    try:
        creds = get_creds(SCOPES)
        service = build('drive', 'v3', credentials=creds)
        file_metadata = service.files().get(fileId=file_id, fields="name, mimeType", supportsAllDrives=True).execute()
        if file_metadata['mimeType'] == 'application/vnd.google-apps.document':
            request = service.files().export_media(fileId=file_id, mimeType='application/pdf', supportsAllDrives=True)
        else:
            request = service.files().get_media(fileId=file_id, supportsAllDrives=True)
        doc = fitz.open(stream=io.BytesIO(request.execute()), filetype="pdf")
        return f"CONTENT_OF_{file_metadata['name']}:\n" + "".join([p.get_text() for p in doc])
    except Exception as e: return f"ERROR: {str(e)}"

def propose_update(app_id: str, target_tab: str, field: str, proposed_value: str, reasoning: str):
    """Stages a change by appending a NEW row to the 'Pending_Approvals' tab."""
    # creds = get_creds(['https://www.googleapis.com/auth/spreadsheets'])
    creds = get_creds(SCOPES)
    service = build('sheets', 'v4', credentials=creds)
    
    # 1. Create a timestamp for the audit trail
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 2. Structure the data as a single row
    # Structure: [Timestamp, App_ID, Tab, Field, Value, Reasoning, Status]
    row_data = [[now, app_id, target_tab, field, str(proposed_value), reasoning, "PENDING"]]
    
    # 3. Use the 'APPEND' method with 'USER_ENTERED' 
    # This ensures it finds the next truly empty row in the sheet
    body = {'values': row_data}
    
    service.spreadsheets().values().append(
        spreadsheetId=CRM_SPREADSHEET_ID,
        range=f"Pending_Approvals!A1",  # Start searching from the top header
        valueInputOption="USER_ENTERED", 
        insertDataOption="INSERT_ROWS", # This explicitly tells Google to add a new row
        body=body
    ).execute()
    
    return f"SUCCESS: {field} for {app_id} added as a new entry in Pending_Approvals."

def update_credit_memo(doc_id: str, data_map: dict):
    """Refines an existing Credit Memo. Use this for further edits."""
    # creds = get_creds(['https://www.googleapis.com/auth/documents', 'https://www.googleapis.com/auth/drive'])
    creds = get_creds(SCOPES)
    doc_service = build('docs', 'v1', credentials=creds)
    drive_service = build('drive', 'v3', credentials=creds)

    try:
        # Guardrail check for Shared Drive access
        drive_service.files().get(fileId=doc_id, supportsAllDrives=True).execute()

        requests = []
        for key, value in data_map.items():
            requests.append({
                'replaceAllText': {
                    'containsText': {'text': f'{{{{{key}}}}}', 'matchCase': True},
                    'replaceText': str(value)
                }
            })
        
        if requests:
            doc_service.documents().batchUpdate(documentId=doc_id, body={'requests': requests}).execute()
            return f"SUCCESS: Memo {doc_id} updated. View: https://docs.google.com/document/d/{doc_id}"
        else:
            return "NOTICE: No data was provided to update the memo."
    except Exception as e:
        return f"ERROR: Could not find or edit document: {str(e)}"

def generate_credit_memo(app_id: str, data_map: dict):
    """
    Clones the Credit Memo template directly into a Shared Drive folder
    to bypass the Service Account's 0GB storage quota.
    """
    # 1. Initialize Services with required scopes
    # creds = get_creds([
    #     'https://www.googleapis.com/auth/documents', 
    #     'https://www.googleapis.com/auth/drive'
    # ])
    creds = get_creds(SCOPES)
    drive_service = build('drive', 'v3', credentials=creds)
    doc_service = build('docs', 'v1', credentials=creds)

    defaults = {
        "Current_Date": datetime.now().strftime("%B %d, %Y"),
        "Assigned_AO": "G. Rao (Bank AI Division)",
        "Bank_Branch_Name": "Bank Corporate Center Ortigas",
        "App_ID": app_id,
        "Facility_Type": "SME Working Capital Loan",
        "Proposed_Amount_PHP": "10,000,000",
        "Appraised_Value": "19,000,000",
        "Loan_Purpose": "Business Expansion",
        "Risk_Rating": "3 - Acceptable",
        "UBO_Status": "Verified - No Sanctions",
        "Sanctions_Check_Result": "CLEAN",
        "DSCR": "1.25x (Estimated)",
        "LTV_Percent": "55%"
    }

    # Merge: data_map (agent's analysis) overrides defaults
    final_data = {**defaults, **data_map}

    try:
        # 2. Locate or Create the Applicant Sub-folder
        # We MUST include supportsAllDrives for every call involving a Shared Drive
        query = f"'{APPLICANTS_ROOT_ID}' in parents and name = '{app_id}' and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
        results = drive_service.files().list(
            q=query,
            supportsAllDrives=True,
            includeItemsFromAllDrives=True,
            fields="files(id)"
        ).execute()
        
        folders = results.get('files', [])

        if not folders:
            # Create sub-folder if it doesn't exist
            folder_metadata = {
                'name': app_id,
                'mimeType': 'application/vnd.google-apps.folder',
                'parents': [APPLICANTS_ROOT_ID]
            }
            target_folder = drive_service.files().create(
                body=folder_metadata,
                supportsAllDrives=True,
                fields='id'
            ).execute()
            target_folder_id = target_folder.get('id')
        else:
            target_folder_id = folders[0]['id']

        # 3. THE QUOTA FIX: Copy the template directly into the target folder.
        # Providing 'parents' in the body and 'supportsAllDrives' in the request
        # tells Google to use the Shared Drive's quota, not the Service Account's.
        copy_metadata = {
            'name': f"Credit_Memo_{app_id}_Draft",
            'parents': [target_folder_id] 
        }
        
        copy_file = drive_service.files().copy(
            fileId=MEMO_TEMPLATE_ID,
            body=copy_metadata,
            supportsAllDrives=True,
            fields='id'
        ).execute()
        
        new_doc_id = copy_file.get('id')

        # 4. Populate Data using Batch Update
        # Note: Docs API doesn't care about Drive storage/Shared Drive settings
        requests = []
        for key, value in final_data.items():
            requests.append({
                'replaceAllText': {
                    'containsText': {'text': f'{{{{{key}}}}}', 'matchCase': True},
                    'replaceText': str(value)
                }
            })
        
        doc_service.documents().batchUpdate(
            documentId=new_doc_id, 
            body={'requests': requests}
        ).execute()

        return f"SUCCESS: Credit Memo drafted for {app_id}. Located in Shared Drive folder. Link: https://docs.google.com/document/d/{new_doc_id}"

    except Exception as e:
        return f"TOOL_ERROR in generate_credit_memo: {str(e)}"

def diagnostic_check():
    """Identifies the service account and tests folder/sheet access."""
    try:
        import requests
        # Fetch the actual email from the Google Metadata Server
        email_req = requests.get(
            "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/email",
            headers={"Metadata-Flavor": "Google"}
        )
        email = email_req.text
        
        # Initialize with the correct variable name
        creds = get_creds(['https://www.googleapis.com/auth/drive.readonly', 'https://www.googleapis.com/auth/spreadsheets.readonly'])
        drive_service = build('drive', 'v3', credentials=creds)
        
        # Test 1: Verify the specific root folder from your .env
        folder = drive_service.files().get(fileId=APPLICANTS_ROOT_ID, supportsAllDrives=True).execute()
        folder_name = folder.get('name')

        # Test 2: List general files (FIXED: changed 'service' to 'drive_service')
        # Added supportsAllDrives here too so it sees everything shared with it
        response = drive_service.files().list(
            pageSize=10, 
            fields="files(id, name)",
            supportsAllDrives=True,
            includeItemsFromAllDrives=True
        ).execute()
        
        files = [f['name'] for f in response.get('files', [])]
        
        return (f"IDENTITY: {email}\n"
                f"ACCESS TO ROOT FOLDER ({folder_name}): SUCCESS\n"
                f"FILES I CAN SEE: {files}")
                
    except Exception as e:
        return f"DIAGNOSTIC_ERROR: {str(e)}"