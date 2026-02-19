import chainlit as cl
import os
import json
from chainlit.data.sql_alchemy import SQLAlchemyDataLayer
from chainlit.data.storage_clients.base import BaseStorageClient
from chainlit.types import AskFileResponse
from chainlit.server import app
from fastapi.staticfiles import StaticFiles

# Mount storage for local file serving
if not os.path.exists("storage"):
    os.makedirs("storage")
app.mount("/files", StaticFiles(directory="storage"), name="files")

# --- Configuration ---
from typing import Union, Dict, Any
import shutil
from agents.qa_squad import QASquad
from utils.excel_generator import generate_zephyr_excel

# --- Storage Client ---
class LocalStorageClient(BaseStorageClient):
    def __init__(self, base_path="storage"):
        self.base_path = base_path
        if not os.path.exists(base_path):
            os.makedirs(base_path)

    async def upload_file(
        self,
        object_key: str,
        data: Union[bytes, str],
        mime: str = "application/octet-stream",
        overwrite: bool = True,
        content_disposition: str | None = None,
    ) -> Dict[str, Any]:
        path = os.path.join(self.base_path, object_key)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        mode = "wb" if isinstance(data, bytes) else "w"
        encoding = None if isinstance(data, bytes) else "utf-8"
        with open(path, mode, encoding=encoding) as f:
            f.write(data)
        return {"object_key": object_key, "url": f"/files/{object_key}"}

    async def delete_file(self, object_key: str) -> bool:
        path = os.path.join(self.base_path, object_key)
        if os.path.exists(path):
            os.remove(path)
            return True
        return False

    async def get_read_url(self, object_key: str) -> str:
        return f"/files/{object_key}"

    async def close(self) -> None:
        pass

# --- Persistence & Auth ---
# 1. Setup Data Layer (SQLite + Local Storage)
storage = LocalStorageClient()
cl_data = SQLAlchemyDataLayer(
    conninfo="sqlite+aiosqlite:///chainlit.db?check_same_thread=False", 
    storage_provider=storage,
    show_logger=True
)

@cl.data_layer
def get_data_layer():
    return cl_data

# 2. Simple Auth Callback (Shared Login)
# 2. Simple Auth Callback (Shared Login)
@cl.password_auth_callback
async def auth_callback(username, password):
    print(f"Auth attempting for: {username}")
    if username == "admin" and password == "admin":
        # Check if user exists to get stable ID
        persisted_user = await cl_data.get_user(identifier="admin")
        if persisted_user:
            return cl.User(id=persisted_user.id, identifier="admin", metadata={"role": "ADMIN", "provider": "credentials"})
        else:
            # First time logic: Create keys? No, just let create_user handle it or init it
            # But we need an ID now.
            # Let's create a deterministic ID or just let it generate one and we save it.
            return cl.User(identifier="admin", metadata={"role": "ADMIN", "provider": "credentials"})
    return None

qa_squad = QASquad()

@cl.on_chat_start
async def start():
    print("--- on_chat_start triggered ---")
    thread_id = cl.user_session.get("id") # Session ID, not thread ID necessarily
    print(f"Session ID: {thread_id}")
    
    # Ensure user is persisted
    user = cl.user_session.get("user")
    if user:
        await cl_data.create_user(user)

    # Force thread creation by sending a message
    await cl.Message(content="Welcome to QA Copilot! Please upload your User Story.").send()

    files = None
    
    # Wait for the user to upload a file
    while files is None:
        files = await cl.AskFileMessage(
            content="Please upload a Jira User Story Export (XML) to begin.",
            accept=["text/xml", "application/xml"],
            max_size_mb=2,
            timeout=180
        ).send()

    file = files[0]
    
    # Read the file content
    with open(file.path, "r", encoding="utf-8") as f:
        file_content = f.read()
        
    # Let the user know we are processing
    msg = cl.Message(content=f"Processing `{file.name}`...")
    await msg.send()
    
    # 2. Pass content to QA Squad (Agent Mock)
    test_cases = await qa_squad.analyze_user_story(file_content)
    
    # Store test cases in user session for retrieval after approval
    cl.user_session.set("generated_test_cases", test_cases)
    # Persist to thread metadata
    await cl_data.update_thread(
        thread_id=cl.context.session.thread_id,
        metadata={"generated_test_cases": test_cases}
    )
    
    await display_test_cases(test_cases)

@cl.on_chat_resume
async def on_chat_resume(thread):
    print(f"--- on_chat_resume triggered for thread {thread['id']} ---")
    
    metadata = thread.get("metadata")
    if isinstance(metadata, str):
        try:
            metadata = json.loads(metadata)
        except:
            metadata = {}
    
    metadata = metadata or {}
    test_cases = metadata.get("generated_test_cases")
    
    if test_cases:
        cl.user_session.set("generated_test_cases", test_cases)
        print("Restored test_cases from metadata.")
        
        # Simple text prompt instead of complex actions
        msg = await cl.Message(
            content="**Session Resumed.**\n\nContext restored. You can:\n- Type **'approve'** to generate the Excel file.\n- Type **'reject'** to start over.\n- Or continue chatting to refine the test cases."
        ).send()
        
        # Make it transient (remove from DB, keep in UI)
        await cl_data.delete_step(msg.id)
    else:
        print("No test_cases found in metadata.")

@cl.on_message
async def on_message(message: cl.Message):
    content = message.content.strip().lower()
    
    # Check for commands
    if content == "approve":
        await cl_data.delete_step(message.id)
        await process_approval()
        return
    elif content == "reject":
        await cl_data.delete_step(message.id)
        await cl.Message(content="Generation rejected. Please restart the session (refresh page) to start over.").send()
        return
    content = message.content.strip().lower()
    
    # Check for commands
    if content == "approve":
        await process_approval()
        return
    elif content == "reject":
        await cl.Message(content="Generation rejected. Please restart the session (refresh page) to start over.").send()
        return

    # Check if we have test cases to refine
    current_test_cases = cl.user_session.get("generated_test_cases")
    
    if not current_test_cases:
        await cl.Message(content="Please upload a User Story (XML) first.").send()
        return

    # Treat message as feedback
    msg = cl.Message(content=f"Refining test cases based on: '{message.content}'...")
    await msg.send()
    
    new_test_cases = await qa_squad.refine_test_cases(current_test_cases, message.content)
    
    if new_test_cases:
        cl.user_session.set("generated_test_cases", new_test_cases)
        # Update persistence
        await cl_data.update_thread(
            thread_id=cl.context.session.thread_id,
            metadata={"generated_test_cases": new_test_cases}
        )
        await display_test_cases(new_test_cases)
    else:
        await cl.Message(content="Could not refine test cases. Please try again.").send()

async def display_test_cases(test_cases: list):
    # Display Proposed Test Cases
    formatted_output = "**Proposed Test Cases** (Latest Version):\n\n"
    
    for i, tc in enumerate(test_cases, 1):
        name = tc.get('Name', '')
        steps = tc.get('Steps', '')
        expected = tc.get('Expected Result', '')
        priority = tc.get('Priority', 'Normal')
        
        formatted_output += f"### {i}. {name} ({priority})\n"
        formatted_output += f"**Steps**:\n{steps}\n\n"
        formatted_output += f"**Expected Result**:\n{expected}\n\n"
        formatted_output += "---\n"

    await cl.Message(
        content=f"{formatted_output}\nPlease review. Type feedback to refine, or Approve to export.",
    ).send()

    # Ask User for Approval
    actions = [
        cl.Action(name="approve", payload={"value": "approve"}, label="✅ Approve & Generate Excel"),
        cl.Action(name="reject", payload={"value": "reject"}, label="❌ Reject / Restart")
    ]
    
    await cl.Message(content="Action:", actions=actions).send()

async def process_approval():
    # 5. Generate Excel
    test_cases = cl.user_session.get("generated_test_cases")
    if not test_cases:
        await cl.Message(content="Error: No test cases found to export.").send()
        return

    output_path = generate_zephyr_excel(test_cases)
    filename = os.path.basename(output_path)
    
    # 6. Send file to user
    elements = [cl.File(name=filename, path=output_path, display="inline")]
    
    await cl.Message(
        content=f"Successfully generated Zephyr Import file: `{filename}`",
        elements=elements
    ).send()

@cl.action_callback("approve")
async def on_approve(action: cl.Action):
    await process_approval()
    await action.remove()

@cl.action_callback("reject")
async def on_reject(action: cl.Action):
    await cl.Message(content="Generation rejected. Please restart the session (refresh page) to start over.").send()
    await action.remove()

@cl.on_chat_resume
async def on_chat_resume(thread):
    print(f"--- on_chat_resume triggered for thread {thread['id']} ---")
    
    metadata = thread.get("metadata")
    if isinstance(metadata, str):
        try:
            metadata = json.loads(metadata)
        except:
            metadata = {}
    
    metadata = metadata or {}
    test_cases = metadata.get("generated_test_cases")
    
    if test_cases:
        cl.user_session.set("generated_test_cases", test_cases)
        print("Restored test_cases from metadata.")
        
        # Simple text prompt instead of complex actions
        await cl.Message(
            content="**Session Resumed.**\n\nContext restored. You can:\n- Type **'approve'** to generate the Excel file.\n- Type **'reject'** to start over.\n- Or continue chatting to refine the test cases."
        ).send()
    else:
        print("No test_cases found in metadata.")
