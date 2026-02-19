import pandas as pd
import os
from datetime import datetime

def generate_zephyr_excel(test_cases: list, output_dir: str = "output") -> str:
    """
    Generates an Excel file compatible with Zephyr Squad import.
    
    Args:
        test_cases (list): A list of dictionaries, where each dict represents a test case.
                           Expected keys: 'Name', 'Steps', 'Expected Result', 'Priority', 'Test Type'
        output_dir (str): Directory to save the file.
        
    Returns:
        str: Path to the generated Excel file.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Standard Zephyr Squad columns (Mapping may vary based on specific Jira config, 
    # but these are common defaults)
    columns = [
        "Name", 
        "Objective", 
        "Precondition", 
        "Test Steps", 
        "Expected Result", 
        "Test Type", 
        "Priority", 
        "Component", 
        "Status"
    ]
    
    # transform input test_cases to match columns if necessary
    data = []
    for tc in test_cases:
        row = {
            "Name": tc.get("Name", "Untitled Case"),
            "Objective": tc.get("Description", ""),
            "Precondition": tc.get("Preconditions", ""),
            "Test Steps": tc.get("Steps", ""),
            "Expected Result": tc.get("Expected Result", ""),
            "Test Type": tc.get("Test Type", "Manual"),
            "Priority": tc.get("Priority", "Normal"),
            "Component": "QA Copilot Gen",
            "Status": "Draft"
        }
        data.append(row)

    df = pd.DataFrame(data, columns=columns)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"test_cases_{timestamp}.xlsx"
    filepath = os.path.join(output_dir, filename)
    
    df.to_excel(filepath, index=False)
    
    return filepath
