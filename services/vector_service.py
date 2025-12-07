from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams
from typing import List, TypedDict, Any
import os
class SearchResultDict(TypedDict):
    content: str
    score: float
    metadata: dict[str, Any]

class VectorService:
    def __init__(self, url:str, collection_name:str):
        embedding_model = os.getenv("EMBEDDING_MODEL_NAME") or os.getenv("GEMINI_EMBEDDING_MODEL_NAME")
        if not embedding_model:
            raise ValueError("EMBEDDING_MODEL_NAME or GEMINI_EMBEDDING_MODEL_NAME is not set")
        self.embeddings = GoogleGenerativeAIEmbeddings(model=str(embedding_model))
        self.client = QdrantClient(url=url)
        self.url = url
        self.collection_name = collection_name
        
        # Ensure collection exists before creating vector_store instance
        if not self.client.collection_exists(self.collection_name):
            # Get vector size by embedding a dummy text
            dummy_embedding = self.embeddings.embed_documents(["dummy_text"])
            vector_size = len(dummy_embedding[0])
            
            # Create collection using existing client
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=vector_size,
                    distance=Distance.COSINE
                )
            )
        
        # Collection now exists, so we can validate config
        self.vector_store = QdrantVectorStore(
            client=self.client,
            collection_name=collection_name,
            embedding=self.embeddings,
            validate_collection_config=True
        )

    def ingest(self, texts:list[str]):
        """
        Ingest texts into the vector store.
        Collection is guaranteed to exist (created in constructor if needed).
        """
        # Collection already exists (created in __init__ if needed)
        ids = self.vector_store.add_texts(texts=texts)
        
        return {
            "success": True,
            "message": "Texts ingested successfully",
            "chunks_created": len(ids),
            "collection_name": self.collection_name
        }



    def search(self, query:str, k:int=5) -> List[SearchResultDict]:
        """
        Search the vector store for the most similar documents to the query.
        """
        results = self.vector_store.similarity_search_with_score(query, k=k)
        output = []
        for doc, score in results:
            output.append({
                "content": doc.page_content,
                "score": float(score),
                "metadata": doc.metadata
            })
        return output