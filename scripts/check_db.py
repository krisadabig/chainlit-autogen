import sys
import os

# Ensure project root is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.rag_manager import RAGManager

def check_db():
    print("Connecting to ChromaDB...")
    rag = RAGManager()
    count = rag.count_docs()
    print(f"Total Documents: {count}")
    
    if count > 0:
        # Get all documents
        # collection.get() returns dict with ids, metadatas, documents, etc.
        data = rag.collection.get()
        
        print("\n--- Stored Documents ---")
        ids = data.get('ids', [])
        metadatas = data.get('metadatas', [])
        documents = data.get('documents', [])
        
        for i, doc_id in enumerate(ids):
            meta = metadatas[i] if i < len(metadatas) else {}
            content = documents[i] if i < len(documents) else ""
            
            print(f"ID: {doc_id}")
            print(f"Metadata: {meta}")
            print(f"Content Snippet: {content[:100]}...") # Show first 100 chars
            print("-" * 40)

if __name__ == "__main__":
    check_db()
