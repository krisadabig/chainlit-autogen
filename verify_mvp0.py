import asyncio
import os
from agents.qa_squad import QASquad
from utils.excel_generator import generate_zephyr_excel

async def verify():
    print("Starting MVP0 Verification...")
    
    # 1. Initialize Squad
    squad = QASquad()
    
    # 2. Mock Input
    dummy_xml = "<user_story>As a user I want to login...</user_story>"
    
    # 3. Analyze
    print("Running Agent Analysis...")
    test_cases = await squad.analyze_user_story(dummy_xml)
    
    if not test_cases:
        print("FAILED: No test cases returned.")
        return
        
    print(f"Success: Generated {len(test_cases)} test cases.")
    
    # 4. Generate Excel
    print("Generating Excel...")
    output_path = generate_zephyr_excel(test_cases, output_dir="verification_output")
    
    if os.path.exists(output_path):
        print(f"SUCCESS: Excel file generated at {output_path}")
    else:
        print("FAILED: Excel file not found.")

if __name__ == "__main__":
    asyncio.run(verify())
