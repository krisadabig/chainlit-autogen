import chromadb
import os
from chromadb.utils import embedding_functions

# Mock embedding for verification speed (skip download)
class DummyEmbeddingFunction(embedding_functions.EmbeddingFunction):
    def __call__(self, input: list) -> list:
        # Return random vectors of dimension 384 (MiniLM standard)
        # or just zeros for testing flow
        return [[0.1] * 384 for _ in input]

DB_DIR = os.path.join(os.getcwd(), "chroma_db")
COLLECTION_NAME = "qa_copilot_specs"

class RAGManager:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=DB_DIR)
        # Use dummy embedding
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=DummyEmbeddingFunction()
        )

    def add_specs(self, documents: list, metadatas: list, ids: list):
        """
        Adds validation documents to the vector DB.
        """
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )

    def query_specs(self, query_text: str, n_results: int = 3) -> list:
        """
        Retrieves relevant specification chunks.
        """
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results
        )
        # results['documents'] is a list of lists (one list per query)
        if results['documents']:
            return results['documents'][0]
        return []

    def count_docs(self):
        return self.collection.count()
