"""
Embeddings generation module for semantic search and RAG pipelines
"""

import json
import numpy as np
import os
from sentence_transformers import SentenceTransformer
from tqdm import tqdm
import logging

logger = logging.getLogger(__name__)


class EmbeddingsGenerator:
    def __init__(self, model_name="all-MiniLM-L6-v2"):
        """
        Initialize embeddings generator with Sentence-BERT model
        
        Args:
            model_name: Sentence-BERT model name (default: lightweight model)
        """
        logger.info(f"Loading embeddings model: {model_name}")
        self.model = SentenceTransformer(model_name)
        logger.info("Model loaded")
    
    def generate_text_embeddings(self, texts):
        """
        Generate embeddings for text segments
        
        Args:
            texts: List of text strings
            
        Returns:
            NumPy array of embeddings (n_texts, embedding_dim)
        """
        logger.info(f"Generating embeddings for {len(texts)} texts...")
        embeddings = self.model.encode(texts, show_progress_bar=True)
        return embeddings
    
    def enrich_dataset_with_embeddings(self, dataset_path, output_path=None):
        """
        Add embeddings to each segment in the dataset
        
        Args:
            dataset_path: Path to dataset.json
            output_path: Path to save enriched dataset (if None, overwrites original)
        """
        if output_path is None:
            output_path = dataset_path.replace(".json", "_with_embeddings.json")
        
        logger.info(f"Loading dataset from {dataset_path}")
        with open(dataset_path, "r") as f:
            dataset = json.load(f)
        
        # Extract all segment texts
        texts = [segment.get("text", "") for segment in dataset.get("segments", [])]
        
        if not texts:
            logger.warning("No text segments found in dataset")
            return
        
        # Generate embeddings
        embeddings = self.generate_text_embeddings(texts)
        
        # Add embeddings to segments
        for i, segment in enumerate(dataset.get("segments", [])):
            segment["embedding"] = embeddings[i].tolist()
        
        # Save enriched dataset
        logger.info(f"Saving enriched dataset to {output_path}")
        with open(output_path, "w") as f:
            json.dump(dataset, f, indent=2)
        
        # Save embeddings separately for FAISS or other vector DB
        embeddings_npy_path = output_path.replace(".json", "_embeddings.npy")
        np.save(embeddings_npy_path, embeddings)
        logger.info(f"Embeddings saved: {embeddings_npy_path}")
        
        return embeddings, dataset
    
    def semantic_search(self, query, embeddings, segments, top_k=5):
        """
        Find most relevant segments using semantic search
        
        Args:
            query: Query text
            embeddings: NumPy array of segment embeddings
            segments: List of segment dictionaries
            top_k: Number of top results
            
        Returns:
            List of top-k matching segments with similarity scores
        """
        from sklearn.metrics.pairwise import cosine_similarity
        
        # Generate query embedding
        query_embedding = self.model.encode([query])[0]
        
        # Calculate similarity scores
        similarities = cosine_similarity([query_embedding], embeddings)[0]
        
        # Get top-k indices
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        # Return results
        results = []
        for idx in top_indices:
            results.append({
                "segment": segments[idx],
                "similarity_score": float(similarities[idx])
            })
        
        return results


class SearchIndex:
    """Simple in-memory search index using FAISS"""
    
    def __init__(self):
        """Initialize search index"""
        self.index = None
        self.segments = []
        self.embeddings = None
    
    def build_index(self, embeddings, segments):
        """
        Build FAISS index
        
        Args:
            embeddings: NumPy array of embeddings
            segments: List of segment dictionaries
        """
        import faiss
        
        logger.info("Building FAISS index...")
        
        # Create index
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        
        # Convert to float32 (required by FAISS)
        embeddings_fp32 = embeddings.astype(np.float32)
        
        # Add vectors to index
        self.index.add(embeddings_fp32)
        
        self.embeddings = embeddings
        self.segments = segments
        
        logger.info(f"Index built with {len(segments)} segments")
    
    def search(self, query_embedding, top_k=5):
        """
        Search the index
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results
            
        Returns:
            Matching segments with distances
        """
        import faiss
        
        query_fp32 = query_embedding.astype(np.float32).reshape(1, -1)
        distances, indices = self.index.search(query_fp32, top_k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.segments):
                results.append({
                    "segment": self.segments[idx],
                    "distance": float(distances[0][i])
                })
        
        return results
    
    def save_index(self, path):
        """Save index to disk"""
        import faiss
        
        logger.info(f"Saving index to {path}")
        faiss.write_index(self.index, path)
        
        # Also save segments as JSON
        segments_path = path.replace(".index", "_segments.json")
        with open(segments_path, "w") as f:
            json.dump(self.segments, f, indent=2)
    
    def load_index(self, path):
        """Load index from disk"""
        import faiss
        
        logger.info(f"Loading index from {path}")
        self.index = faiss.read_index(path)
        
        # Load segments
        segments_path = path.replace(".index", "_segments.json")
        with open(segments_path, "r") as f:
            self.segments = json.load(f)
