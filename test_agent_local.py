import os
from sme_loan_agent.sub_agents.underwriting_agent import underwriting_agent

def test_mcp_connection():
    print("🚀 Starting BDO Agent Smoke Test...")
    
    try:
        # 1. Check if the agent's tools are loaded
        tools = underwriting_agent.tools
        print(f"📦 Total tools detected: {len(tools)}")
        
        # 2. Look for MCP specific tools
        # (Assuming your server.py provides a tool named 'calculate_dscr' or similar)
        mcp_tools = [t for t in tools if hasattr(t, 'name')]
        
        print("🛠️  Available Tools:")
        for tool in tools:
            # Handle different tool object types in ADK 1.26.0
            tool_name = getattr(tool, 'name', str(tool))
            print(f"  - {tool_name}")

        if len(tools) > 0:
            print("\n✅ SUCCESS: Agent initialized and tools are mapped.")
        else:
            print("\n⚠️  WARNING: Agent initialized but no tools were found.")
            
    except Exception as e:
        print(f"\n❌ FAILED: {str(e)}")
        print("\nTip: Check if 'mcp_registry/server.py' exists and is syntactically correct.")

if __name__ == "__main__":
    test_mcp_connection()