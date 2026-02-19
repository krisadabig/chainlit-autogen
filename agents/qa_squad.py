import json
import autogen
import os
from dotenv import load_dotenv
from utils.xml_parser import parse_jira_xml
from utils.rag_manager import RAGManager

load_dotenv()

# Configuration for AutoGen
config_list = [
    {
        "model": "gemini-2.5-flash", # Using 2.5 Flash as standard, user can change to gemini-2.0-flash-exp if needed
        "api_key": os.getenv("GOOGLE_API_KEY"),
        "api_type": "google"
    }
]

llm_config = {
    "config_list": config_list,
    "temperature": 0.2, 
    "timeout": 120,
}

class QASquad:
    def __init__(self):
        self.rag = RAGManager()

    async def analyze_user_story(self, story_content: str) -> list:
        """
        Analyzes the user story using AutoGen + RAG and returns a list of test cases.
        """
        
        # 1. Parse XML
        parsed_data = parse_jira_xml(story_content)
        if "error" in parsed_data:
            print(f"Error parsing XML: {parsed_data['error']}")
            return []
            
        summary = parsed_data.get("summary", "")
        description = parsed_data.get("description", "")
        criteria = parsed_data.get("acceptance_criteria", "")
        
        print(f"Parsed Story: {parsed_data.get('summary')}")
        
        # 2. Retrieve RAG Context
        # Using summary + description for query
        query = f"{parsed_data.get('summary')} {parsed_data.get('description')}"
        context_chunks = self.rag.query_specs(query)
        print(f"Retrieved {len(context_chunks)} context chunks from RAG.")
        
        context_str = "\n\n".join(context_chunks)
        
        # 3. Formulate Prompt
        # Simplified for PoC: Single prompt to QA Lead
        prompt = f"""
        User Story:
        Summary: {parsed_data.get('summary')}
        Priority: {parsed_data.get('priority')}
        Description: {parsed_data.get('description')}
        Acceptance Criteria: {parsed_data.get('acceptance_criteria')}
        
        Relevant System Specs (As-Is):
        {context_str}
        
        Task:
        Generate a comprehensive set of test cases for this User Story.
        Use the System Specs to ensure regression coverage and accurate steps.
        
        Output Format:
        Return ONLY a JSON list of objects. Each object must have:
        - Name: Test Case Title
        - Steps: Step by step instructions
        - Expected Result: What should happen
        - Priority: (e.g., High, Medium, Low)
        - Test Type: (e.g., Functional, Regression, Performance)
        
        Example:
        [
            {{
                "Name": "Verify Login", 
                "Steps": "1. Go to login page\\n2. Enter valid creds", 
                "Expected Result": "Dashboard loads",
                "Priority": "High",
                "Test Type": "Functional"
            }}
        ]
        """
        
        # 4. Initiate Chat
        # In a full AutoGen setup, we'd have a chat between UserProxy and QA_Lead.
        # For this MVP, we just ask the QA_Lead directly or via a simple initiation.
        
        try:
            # Create the Assistant Agent (QA Lead) who will carry out the task
            qa_lead = autogen.AssistantAgent(
                name="QA_Lead",
                llm_config=llm_config,
                system_message="You are a Senior QA Engineer. Generate detailed Test Cases based on the provided User Story and System Specs. Output ONLY a raw JSON list."
            )

            # Create the User Proxy (You) who gives the command
            user_proxy = autogen.UserProxyAgent(
                name="User_Proxy",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=0,
                code_execution_config=False
            )
            
            print("Initiating chat with QA Lead...")
            user_proxy.initiate_chat(
                qa_lead,
                message=prompt
            )
            
            last_msg = user_proxy.last_message()["content"]
            return self._parse_json_response(last_msg)
            
        except Exception as e:
            print(f"FAILED: Agent execution error: {e}")
            return []

    async def refine_test_cases(self, current_test_cases: list, feedback: str) -> list:
        """
        Refines existing test cases based on user feedback.
        """
        prompt = f"""
        Current Test Cases (JSON):
        {json.dumps(current_test_cases, indent=2)}
        
        User Feedback:
        "{feedback}"
        
        Task:
        Update the test cases based on the user's feedback. 
        Modify, add, or remove test cases as requested.
        Keep the same JSON structure.
        
        Output Format:
        Return ONLY a raw JSON list of objects.
        """
        
        try:
            qa_lead = autogen.AssistantAgent(
                name="QA_Lead",
                llm_config=llm_config,
                system_message="You are a Senior QA Engineer. Update the test cases based on feedback. Output ONLY a raw JSON list."
            )

            user_proxy = autogen.UserProxyAgent(
                name="User_Proxy",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=0,
                code_execution_config=False
            )
            
            user_proxy.initiate_chat(qa_lead, message=prompt)
            last_msg = user_proxy.last_message()["content"]
            
            return self._parse_json_response(last_msg)
            
        except Exception as e:
            print(f"Refinement Error: {e}")
            return current_test_cases

    async def is_relevant_input(self, user_input: str) -> bool:
        """
        Checks if the user input is relevant to the QA context.
        """
        prompt = f"""
        User Input: "{user_input}"
        
        Context: You are a QA Copilot assisting with software testing and test case generation.
        
        Task: 
        Determine if the User Input is relevant to:
        1. Software Testing / QA
        2. The specific test cases being discussed
        3. The User Story or Requirements
        4. Valid commands (approve, reject) or feedback on the output
        
        If the input is completely unrelated (e.g. "What is the capital of France?", "Write a poem"), answer NO.
        If it is even remotely related or a valid conversational follow-up, answer YES.
        
        Output: ONLY "YES" or "NO".
        """
        
        try:
            # We can use a simpler/cheaper model configuration if available, 
            # but for now reusing the existing one is fine for PoC.
            # Using a temporary agent for this classification
            classifier = autogen.AssistantAgent(
                name="Classifier",
                llm_config=llm_config,
                system_message="You are a classifier. Output ONLY 'YES' or 'NO'."
            )
            
            user_proxy = autogen.UserProxyAgent(
                name="User_Proxy_Classifier",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=0,
                code_execution_config=False
            )
            
            user_proxy.initiate_chat(classifier, message=prompt)
            last_msg = user_proxy.last_message()["content"].strip().upper()
            
            print(f"Guardrail Check: '{user_input}' -> {last_msg}")
            
            return "YES" in last_msg
            
        except Exception as e:
            print(f"Guardrail Error: {e}")
            # Fail safe: Allow input if check fails
            return True

    def _parse_json_response(self, response_text: str) -> list:
        try:
            # Handle potential wrapping of JSON in markdown blocks
            cleaned = response_text
            if "```json" in cleaned:
                cleaned = cleaned.split("```json")[1].split("```")[0].strip()
            elif "```" in cleaned:
                 cleaned = cleaned.split("```")[1].split("```")[0].strip()
            
            print(f"Raw Agent Output: {cleaned[:200]}...") 
            return json.loads(cleaned)
        except Exception as e:
            print(f"Error parsing JSON: {e}")
            print(f"Raw Output: {response_text}")
            return []
