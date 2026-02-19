# QA Copilot (Chainlit + AutoGen + RAG)

A comprehensive AI-powered QA Assistant designed to automate the generation of test cases from requirement documents. It leverages **Chainlit** for the chat interface, **Microsoft AutoGen** for agentic reasoning, and **RAG (Retrieval-Augmented Generation)** to ground outputs in historical context.

## 🌟 Features

-   **Deep Document Analysis**: Supports parsing of **Jira User Story XML exports** and **Word Documents (.docx)** to extract acceptance criteria and requirement details.
-   **Context-Aware Generation**: Uses **ChromaDB** to retrieve similar past test cases and relevant domain knowledge, ensuring consistency with existing standards.
-   **Agentic Intelligence**: Powered by **Google Gemini 2.5 Flash** (via AutoGen), the "QA Squad" agent analyzes requirements, identifies edge cases, and proposes comprehensive test scenarios.
-   **NLP-First Interaction**: purely conversational interface. No complex buttons—just talk to the agent to refine, approve, or reject work.
-   **Zephyr/Excel Export**: Automatically formats approved test cases into an Excel template ready for import into Jira/Zephyr.
-   **Persistent Session History**: All chats, steps, and feedback are stored in a local **SQLite** database (`chainlit.db`), allowing you to resume complex tasks days later.
-   **Multi-User Support**: Basic authentication system (default: `admin`/`admin`) to segregate user threads.

---

## 🛠 Prerequisites

Before you begin, ensure you have the following installed:

-   **Python 3.10+**: Required for the latest AI libraries.
-   **Git**: For version control.
-   **Google AI Studio API Key**: You need a valid API key for Gemini models. Get one [here](https://aistudio.google.com/).

---

## 🚀 Installation Guide

Follow these steps to set up the project locally.

### 1. Clone the Repository
```bash
git clone git@github.com:krisadabig/chainlit-autogen.git
cd chainlit-autogen
```

### 2. Set Up Virtual Environment
It's recommended to use a virtual environment to manage dependencies.

```bash
python -m venv .venv
# Activate the environment
source .venv/bin/activate  # macOS/Linux
# .venv\Scripts\activate   # Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```
*Note: This may take a few minutes as it installs heavy libraries like `langchain`, `chromadb`, and `autogen`.*

---

## ⚙️ Configuration

The application relies on environment variables for API tokens and security settings.

### 1. Create `.env` File
Copy the example configuration:
```bash
cp .env.example .env
```

### 2. Configure Environment Variables
Open `.env` in your text editor and populate the following values:

-   **`GOOGLE_API_KEY`**: Paste your Gemini API key here.
-   **`CHAINLIT_AUTH_SECRET`**: A secret key used to sign session cookies.

**How to generate a secure secret:**
Run the following command in your terminal:
```bash
chainlit create-secret
```
Copy the output string and paste it into your `.env` file as the value for `CHAINLIT_AUTH_SECRET`.

---

## 🗄 Database Initialization

The system uses two types of storage: **SQLite** for chat history and **ChromaDB** for vector knowledge.

### 1. Initialize SQLite (Chat History)
Run the initialization script to create the necessary tables (`users`, `threads`, `steps`, etc.) in `chainlit.db`.

```bash
python scripts/create_tables.py
```
*Output: "Tables created successfully."*

### 2. Ingest Knowledge Base (RAG)
To make the AI smarter, you can feed it existing specification documents.
1.  Place your reference `.xml` or `.docx` files in the `specs/` directory.
2.  Run the ingestion script:

```bash
python scripts/ingest_docs.py
```
*This script parses documents in `specs/`, chunks them, generates embeddings, and stores them in `./chroma_db`.*

---

## ▶️ Running the Application

To start the QA Copilot:

```bash
chainlit run app.py -w
```
-   `-w`: Enables auto-reload (watch mode) for development.

**Access the UI:**
Open your browser and navigate to: [http://localhost:8000](http://localhost:8000)

**Login Credentials:**
-   **Username**: `admin`
-   **Password**: `admin`
*Note: You can modify the authentication logic in `app.py` (search for `@cl.password_auth_callback`).*

---

## 📖 Usage Workflow

### 1. Upload Requirement
-   Upon logging in, the bot will ask you to upload a **Jira User Story (XML)**.
-   Drag and drop your file. The agent will immediately start analyzing functionality, acceptance criteria, and constraints.

### 2. Review Proposed Test Cases
-   The "QA Squad" agent will generate a list of test cases including:
    -   **Test Name** (e.g., `TC_Login_001_VerifySuccess`)
    -   **Steps to reproduce**
    -   **Expected Results**
    -   **Priority**
-   It will present these in the chat for your review.

### 3. Refine (The "Human-in-the-loop")
-   Instead of static buttons, you interact naturally.
-   **Feedback**: "The login test should also check for locked accounts." -> The agent updates the test suite.
-   **Correction**: "Remove TC_003, it's out of scope." -> The agent removes it.

### 4. Approve & Export
-   When satisfied, type:  
    **`approve`**
-   The system will generate an Excel file (`.xlsx`) formatted for Zephyr and provide a download link.

### 5. Reject / Restart
-   If the generation is completely off, type:  
    **`reject`**
-   This resets the generation context (though your chat history remains).

### 6. Resuming a Session
-   You can close the tab and come back days later.
-   Select the previous chat from the history sidebar.
-   The bot will greet you: *"Session Resumed... Type 'approve' to generate..."*
-   Your context (uploaded story, generated cases) is restored from the database.

---

## 📂 Project Structure

-   **`app.py`**: The main entry point. Handles the Chainlit UI, authentication, file uploads, and specific chat events (`on_message`, `on_chat_resume`).
-   **`agents/`**
    -   `qa_squad.py`: Defines the `QASquad` class. Configuration for the AutoGen agent, system prompts, and the core logic for generating/refining test cases via Gemini.
-   **`utils/`**
    -   `rag_manager.py`: Manages ChromaDB interactions. Handles querying the vector DB for context.
    -   `xml_parser.py`: Logic to scrub and extract data from Jira XML exports.
    -   `excel_generator.py`: Uses `openpyxl` to create formatted Excel files from the JSON test case data.
-   **`scripts/`**
    -   `create_tables.py`: SQL schema definition for SQLite.
    -   `ingest_docs.py`: ETL script for loading documents into RAG.
    -   `check_sqlite.py`: Utility to inspect DB contents (debugging).
    -   `migrate_db_loose_constraints.py`: A migration script used to patch older DB schemas.
-   **`specs/`**: Local directory for storing raw requirement documents. (Gitignored, except for `.gitkeep`).
-   **`storage/`**: Temporary directory for serving generated files to the UI.
-   **`chainlit.md`**: The welcome screen markdown content.

---

## ❓ Troubleshooting

**Q: I get `sqlite3.IntegrityError` when resuming logs.**
A: This was a known issue with older schemas. Run `python scripts/migrate_db_loose_constraints.py` to fix the `NOT NULL` constraint on `createdAt`.

**Q: The "Approve" command doesn't work after resume.**
A: Ensure you actually see the "Session Resumed" message. If the metadata wasn't saved correctly in previous versions, the bot might not know what to approve. New sessions will work fine.

**Q: My XML file isn't parsing.**
A: The parser expects standard Jira XML exports. Ensure your XML has fields like `<summary>` and `<description>`. Check `utils/xml_parser.py` to adapt to your specific schema.

**Q: `ImportError` on startup.**
A: Make sure you activated your virtual environment (`source .venv/bin/activate`) before running `chainlit run`.

---

## 🤝 Contributing

1.  Fork the repo.
2.  Create a feature branch (`git checkout -b feature/amazing-feature`).
3.  Commit your changes.
4.  Push to the branch.
5.  Open a Pull Request.

---

**Happy Testing!** 🚀
