# SME Loan Agent (FSI)

An AI-driven agentic workflow designed for Financial Services Institutions (FSI) to automate the Small and Medium Enterprise (SME) loan application process.

## 🚀 Architecture

The system utilizes a modular "Sub-Agent" architecture to handle specific stages of the loan lifecycle:

- **Intake Agent**: Handles initial data collection and document verification.
- **Underwriting Agent**: Performs risk assessment and credit scoring.
- **Closing Agent**: Manages final approval workflows and contract generation.

## 🛠️ Project Structure

- `sub_agents/`: Contains the logic for specialized domain agents.
- `tools/`: Shared workspace tools used by agents to interact with external data.
- `agent.py`: The primary entry point/orchestrator for the SME Loan Agent.

## 📦 Prerequisites

- Python 3.9+
- Docker (for containerized deployment)
- Google Cloud Service Account (placed as `service_account.json`)

## ⚙️ Setup

1. **Clone the repository:**

   ```bash
   git clone <repository-url>
   cd FSI_LOAN_AGENT
   ```

2. **Create a virtual env:**

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**

   ```bash
   pip install -r sme_loan_agent/requirements.txt
   ```

4. **Configure Environment:**
   Create a `.env` file in the root directory and add your API keys and configuration variables. Ensure your `service_account.json` is present in the root (it is ignored by git).

## 🚀 Deployment to Agent Engine

    ```bash
    adk deploy agent_engine sme_loan_agent   --project=genai-at-work-485107   --region=us-central1   --staging_bucket=gs://genai-at-work-485107-fsi-adk-staging   --display_name="SME Loan Agent - Re"
    ```

## Connect Agent to Gemini Enterprise

Replace {AGENT-ID} with ID from Agent Engine.
`bash
    curl -X POST \
    -H "Authorization: Bearer $(gcloud auth print-access-token)" \
    -H "Content-Type: application/json" \
    -H "X-Goog-User-Project: genai-at-work-485107" \
    "https://discoveryengine.googleapis.com/v1alpha/projects/genai-at-work-485107/locations/global/collections/default_collection/engines/fsi-gemini-enterprise-1772_1772013013359/assistants/default_assistant/agents" \
    -d '{
    "displayName": "SME Loan Agent - Re",
    "description": "A specialized Senior Credit Analyst agent for SME Loan processing. It automates document intake, performs financial spreading, and manages the Credit Memo lifecycle.",
    "icon": {
        "uri": "https://fonts.gstatic.com/s/i/short-term/release/googlesymbols/account_balance/default/48px.svg"
    },
    "adkAgentDefinition": {
        "toolSettings": {
        "toolDescription": "Analyze Financials, Generate Credit Memos, and Manage CRM Updates"
        },
        "provisionedReasoningEngine": {
        "reasoningEngine": "projects/genai-at-work-485107/locations/us-central1/reasoningEngines/{AGENT-ID}"
        }
    }
    }'
    `
