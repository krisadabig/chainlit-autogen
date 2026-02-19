import os
import argparse
import glob
import sys

# Ensure project root is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.rag_manager import RAGManager
from utils.rag_manager import RAGManager
from utils.xml_parser import parse_jira_xml
from utils.docx_parser import parse_docx

def ingest_documents(input_dir: str):
    """
    Reads all .md, .txt, and Jira .xml files from input_dir and ingests them into ChromaDB.
    """
    if not os.path.exists(input_dir):
        print(f"Error: Directory '{input_dir}' not found.")
        return

    # Glob all supported files
    files = glob.glob(os.path.join(input_dir, "**/*.md"), recursive=True) + \
            glob.glob(os.path.join(input_dir, "**/*.txt"), recursive=True) + \
            glob.glob(os.path.join(input_dir, "**/*.xml"), recursive=True) + \
            glob.glob(os.path.join(input_dir, "**/*.docx"), recursive=True)
            
    print(f"Found {len(files)} files in {input_dir}")
    if not files:
        print("No documents found to ingest.")
        return

    documents = []
    metadatas = []
    ids = []

    for i, filepath in enumerate(files):
        try:
            filename = os.path.basename(filepath)
            
            if filepath.endswith(".xml"):
                with open(filepath, "r", encoding="utf-8") as f:
                    xml_content = f.read()
                
                parsed = parse_jira_xml(xml_content)
                if "error" in parsed:
                    print(f"Skipping {filename}: {parsed['error']}")
                    continue
                    
                # Format XML content for RAG context
                content = f"Source: {filename}\n"
                content += f"Type: Jira User Story / Spec\n"
                content += f"Summary: {parsed.get('summary', '')}\n"
                content += f"Priority: {parsed.get('priority', '')}\n"
                content += f"Description:\n{parsed.get('description', '')}\n"
                if parsed.get('acceptance_criteria'):
                    content += f"Acceptance Criteria:\n{parsed.get('acceptance_criteria', '')}\n"
            
            elif filepath.endswith(".docx"):
                docx_content = parse_docx(filepath)
                if docx_content.startswith("Error"):
                    print(f"Skipping {filename}: {docx_content}")
                    continue
                content = f"Source: {filename}\nType: Word Document Spec\n\n{docx_content}"

            else:
                # Handle MD/TXT
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()
            
            documents.append(content)
            metadatas.append({"source": filename})
            # Use filename as deterministic ID to prevent duplicates
            ids.append(filename)
            
        except Exception as e:
            print(f"Error reading {filepath}: {e}")

    if documents:
        rag = RAGManager()
        # Use upsert to update existing docs or add new ones
        rag.collection.upsert(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        print(f"Successfully processed {len(documents)} documents (upserted).")
        print(f"Total documents in DB: {rag.count_docs()}")
    else:
        print("No valid documents to ingest.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest documentation into QA Copilot RAG.")
    parser.add_argument("--input", "-i", type=str, required=True, help="Directory containing .md or .txt files")
    args = parser.parse_args()
    
    if not os.path.exists(args.input):
        print(f"Error: Directory '{args.input}' does not exist.")
    else:
        ingest_documents(args.input)
