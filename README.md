# QA Copilot (Chainlit + AutoGen + RAG)

A Chainlit-based application that acts as a QA Copilot. It ingests Jira User Stories (XML) or Word Documents, uses RAG (ChromaDB) to retrieve relevant historical context, and employs Google Gemini (via AutoGen) to generate comprehensive test cases. It also supports exporting these test cases to Excel for Zephyr/Jira.

## Features

-   **User Story Analysis**: Upload XML or DOCX files to extract requirements.
-   **RAG Context**: Retrieves similar past test cases and stories from a vector database (ChromaDB).
-   **AI Generation**: Uses Gemini 2.5 Flash to generate test cases based on the story and retrieved context.
-   **Interactive Refinement**: Chat with the agent to refine or add test cases.
-   **Excel Export**: Download the approved test cases in a format suitable for Zephyr import.
-   **Chat History**: Persistent chat history using SQLite.

## Prerequisites

-   Python 3.10 or higher
-   A Google AI Studio API Key (Gemini)

## Installation

1.  **Clone the repository:**
    ```bash
    git clone git@github.com:krisadabig/chainlit-autogen.git
    cd chainlit-autogen
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## Configuration

1.  **Environment Variables:**
    Copy `.env.example` to `.env` and fill in your API keys.
    ```bash
    cp .env.example .env
    ```
    Edit `.env`:
    ```ini
    GOOGLE_API_KEY=your_gemini_api_key_here
    CHAINLIT_AUTH_SECRET=your_generated_secret
    ```
    **To generate a secure secret, run:**
    ```bash
    chainlit create-secret
    ```
    Then paste the output into `.env` as the value for `CHAINLIT_AUTH_SECRET`.

## Database Setup

Before running the app, you need to initialize the databases.

1.  **Initialize SQLite (Chat History):**
    ```bash
    python scripts/create_tables.py
    ```

2.  **Ingest Knowledge Base (RAG):**
    Place your reference documents (XML specs, etc.) in the `specs/` folder (optional, if you have your own data).
    Then run the ingestion script to populate ChromaDB:
    ```bash
    python scripts/ingest_docs.py
    ```

## Running the Application

1.  **Start Chainlit:**
    ```bash
    chainlit run app.py -w
    ```

2.  **Access the UI:**
    Open your browser at `http://localhost:8000`.

3.  **Login:**
    -   Username: `admin`
    -   Password: `admin`

## Project Structure

-   `app.py`: Main Chainlit application entry point.
-   `agents/`: Contains the AutoGen agent logic (`qa_squad.py`).
-   `utils/`: Helper functions for RAG (`rag_manager.py`), parsing (`xml_parser.py`, `docx_parser.py`), and Excel generation.
-   `scripts/`: Database initialization and maintenance scripts.
-   `specs/`: Directory for reference documents (ignored in git, use for local knowledge base).
