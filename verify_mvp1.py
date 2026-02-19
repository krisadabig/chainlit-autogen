import asyncio
import os
from agents.qa_squad import QASquad
from utils.xml_parser import parse_jira_xml

async def verify():
    print("Starting MVP1 Verification...")
    
    # 1. Initialize Squad
    squad = QASquad()
    
    # 2. Read Real XML
    with open("sample_data/story.xml", "r") as f:
        xml_content = f.read()

    # 3. Analyze (This triggers real RAG + AutoGen)
    print("Running Agent Analysis (Expect RAG logs)...")
    try:
        test_cases = await squad.analyze_user_story(xml_content)
    except Exception as e:
        print(f"FAILED: Agent execution error: {e}")
        return
    
    if not test_cases:
        print("FAILED: No test cases returned.")
        return
        
    print(f"Success: Generated {len(test_cases)} test cases.")
    print("Sample Test Case:", test_cases[0])

if __name__ == "__main__":
    asyncio.run(verify())
