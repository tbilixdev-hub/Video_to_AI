"""
RAG System for Video AI Datasets
Retrieves relevant content from video datasets and generates AI responses
"""

import json
import os
import threading
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
import logging

import rag_system.config as config

logging.basicConfig(level=getattr(logging, config.LOG_LEVEL.upper(), logging.INFO))
logger = logging.getLogger(__name__)


class RAGEngine:
    def __init__(self, dataset_dir=None):
        """
        Initialize RAG Engine with video dataset
        
        Args:
            dataset_dir: Directory containing dataset_with_embeddings.json, embeddings, and index.
        """
        self.dataset_dir = Path(dataset_dir or config.DEFAULT_DATASET_DIR)
        self.dataset = None
        self.segments = None
        self.transcript = None
        self.embeddings = None
        self.index = None
        self.model = None
        self.frames_metadata = None
        self.frame_segments = None
        self._init_lock = threading.Lock()
    
    # ---------- Loading ----------
    def load_models(self):
        """Load sentence transformer (cached)"""
        logger.info("Loading semantic search model...")
        # Force offline mode if cache is present to avoid network calls in restricted environments
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
        cache_folder = config.MODEL_CACHE_DIR
        os.makedirs(cache_folder, exist_ok=True)
        model_id = config.EMBEDDING_MODEL

        # If the model is a repo id, try to resolve a cached snapshot locally to avoid network
        candidate = Path(cache_folder) / f"models--{model_id.replace('/', '--')}" / "snapshots"
        if candidate.exists():
            snapshots = [d for d in candidate.iterdir() if d.is_dir()]
            if snapshots:
                # Pick the latest snapshot folder (sorted by mtime)
                snapshots.sort(key=lambda p: p.stat().st_mtime, reverse=True)
                model_id = str(snapshots[0])
                logger.info(f"Using cached model snapshot: {model_id}")

        self.model = SentenceTransformer(model_id, cache_folder=cache_folder)
        logger.info("✓ Model loaded")

    def _encode_segments(self, segments):
        """Encode a list of segments (dicts with 'text')."""
        if not segments:
            return np.zeros((0, config.EMBEDDING_DIMENSION), dtype=np.float32)
        texts = [s.get("text", "") for s in segments]
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings.astype(np.float32)

    def _build_frame_segments(self, frames_meta):
        """Create pseudo-text segments from frames (objects + timestamp)."""
        frame_segments = []
        for frame in frames_meta:
            ts = frame.get("timestamp", 0)
            objs = frame.get("detected_objects", [])
            obj_names = list({o.get("class", "") for o in objs if isinstance(o, dict) and o.get("class")})
            label = ", ".join(sorted(obj_names)) if obj_names else "visual content"
            caption = f"Frame at {ts:.2f}s showing: {label}."
            frame_segments.append({
                "text": caption,
                "start_time": ts,
                "duration": 0,
                "type": "frame",
                "metadata": {
                    "frame_file": frame.get("filename"),
                    "detected_objects": obj_names
                }
            })
        if frame_segments:
            logger.info(f"✓ Built {len(frame_segments)} frame captions for retrieval")
        return frame_segments
    
    def _resolve_paths(self):
        """Compute all expected file paths"""
        return {
            "dataset": self.dataset_dir / "dataset_with_embeddings.json",
            "embeddings": self.dataset_dir / "dataset_with_embeddings_embeddings.npy",
            "index": self.dataset_dir / "search_index.index",
            "segments": self.dataset_dir / "search_index_segments.json",
            "transcript": self.dataset_dir / "transcript.json",
        }
    
    def load_dataset(self):
        """Load dataset, embeddings, segments, and index; rebuild index if missing or incompatible."""
        with self._init_lock:
            paths = self._resolve_paths()

            if not paths["dataset"].exists():
                raise FileNotFoundError(f"Dataset not found at {paths['dataset']}")

            logger.info(f"Loading dataset from {paths['dataset']}")
            with open(paths["dataset"], "r") as f:
                self.dataset = json.load(f)

            # Load transcript if present
            if paths["transcript"].exists():
                with open(paths["transcript"], "r") as f:
                    self.transcript = json.load(f)

            # Segments metadata (text, timestamps)
            if paths["segments"].exists():
                with open(paths["segments"], "r") as f:
                    self.segments = json.load(f)
            else:
                self.segments = self.dataset.get("segments", [])

            # Frames metadata (for visual captions)
            frames_file = self.dataset_dir / "frames_metadata.json"
            if frames_file.exists():
                with open(frames_file, "r") as f:
                    self.frames_metadata = json.load(f)
            else:
                self.frames_metadata = []

            # Embeddings
            if paths["embeddings"].exists():
                self.embeddings = np.load(paths["embeddings"])
            else:
                # Try to recover from embedded vectors inside dataset
                embedded = [s.get("embedding") for s in self.segments or [] if "embedding" in s]
                if embedded:
                    self.embeddings = np.array(embedded, dtype=np.float32)
                else:
                    self.embeddings = None

            # If embeddings missing or count mismatch, regenerate from text
            if self.embeddings is None or len(self.embeddings) != len(self.segments):
                logger.warning("Embeddings missing or mismatched; regenerating from segment text.")
                self.embeddings = self._encode_segments(self.segments)

            # Build frame caption segments and append
            if self.frames_metadata:
                self.frame_segments = self._build_frame_segments(self.frames_metadata)
                if self.frame_segments:
                    frame_emb = self._encode_segments(self.frame_segments)
                    self.segments = (self.segments or []) + self.frame_segments
                    self.embeddings = np.vstack([self.embeddings, frame_emb]) if self.embeddings is not None else frame_emb

            # Load or rebuild index
            self.index = self._load_or_build_index(paths)

            # Final sanity
            if self.embeddings is not None and self.segments is not None:
                n_emb, n_seg = len(self.embeddings), len(self.segments)
                if n_emb != n_seg:
                    logger.warning(f"Embeddings count ({n_emb}) != segments count ({n_seg}); truncating to min.")
                    keep = min(n_emb, n_seg)
                    self.embeddings = self.embeddings[:keep]
                    self.segments = self.segments[:keep]

            return True
    
    def _load_or_build_index(self, paths):
        """Load FAISS index if compatible; otherwise build from embeddings."""
        expected_dim = config.EMBEDDING_DIMENSION

        # Try loading index
        if paths["index"].exists():
            index = faiss.read_index(str(paths["index"]))
            if index.d != expected_dim:
                logger.warning(f"Index dimension {index.d} != expected {expected_dim}; rebuilding index.")
            else:
                logger.info("✓ Search index loaded")
                return index

        # Build new index
        if self.embeddings is None:
            raise RuntimeError("No embeddings available to build search index.")

        logger.info("Building FAISS index from embeddings...")
        index = faiss.IndexFlatL2(expected_dim)
        emb = self.embeddings.astype(np.float32)
        index.add(emb)
        faiss.write_index(index, str(paths["index"]))
        logger.info(f"✓ Rebuilt and saved index at {paths['index']}")
        # Save segments alongside index for compatibility
        with open(paths["segments"], "w") as f:
            json.dump(self.segments, f, indent=2)
        return index

    # ---------- Search ----------
    def semantic_search(self, query, top_k=5):
        """Search for relevant segments using semantic similarity."""
        if self.model is None or self.index is None or self.segments is None:
            raise RuntimeError("RAG engine not initialized")

        top_k = max(1, min(top_k, config.MAX_TOP_K))

        # Encode and search
        query_embedding = self.model.encode([query])[0].astype(np.float32).reshape(1, -1)
        distances, indices = self.index.search(query_embedding, min(top_k, len(self.segments)))

        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx < 0 or idx >= len(self.segments):
                continue
            segment = self.segments[idx]
            similarity = 1 / (1 + distance)  # Convert L2 distance to bounded similarity
            sim = float(similarity)
            results.append({
                'text': segment.get('text', ''),
                'timestamp': segment.get('start_time', 0),
                'duration': segment.get('duration', 0),
                'similarity': sim,
                'confidence': sim,  # backward compatibility with UI
                'metadata': segment.get('metadata', {})
            })

        # Apply optional threshold
        if config.SIMILARITY_THRESHOLD > 0:
            results = [r for r in results if r['similarity'] >= config.SIMILARITY_THRESHOLD]

        return results
    
    # ---------- Helpers ----------
    def get_context_for_query(self, query, top_k=5):
        """Get relevant context from dataset for a query."""
        results = self.semantic_search(query, top_k)
        if not results:
            return ""
        
        context_parts = []
        for i, result in enumerate(results, 1):
            time_str = f"{int(result['timestamp']//60)}:{int(result['timestamp']%60):02d}"
            context_parts.append(f"[Source {i} @ {time_str}]\n{result['text']}\n")
        return "\n---\n".join(context_parts)
    
    def extract_keywords(self, text, top_n=5):
        """Extract important keywords from text."""
        from collections import Counter
        import re
        
        words = re.findall(r'\b\w+\b', text.lower())
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'is', 'was', 'are', 'been'}
        words = [w for w in words if w not in stop_words and len(w) > 3]
        
        counter = Counter(words)
        return dict(counter.most_common(top_n))
    
    def summarize_context(self, text, max_sentences=3):
        """Summarize context to key points."""
        sentences = text.split('.')
        summary = '. '.join(sentences[:max_sentences])
        return summary.strip()
    
    def format_response(self, answer, sources):
        """Format final response with citations."""
        return {
            'answer': answer,
            'sources': sources,
            'confidence': float(np.mean([s['similarity'] for s in sources])) if sources else 0.0
        }
    
    def chat(self, query, use_llm=False):
        """Answer a query using RAG."""
        logger.info(f"Query: {query}")
        
        sources = self.semantic_search(query, top_k=5)
        if not sources:
            return {
                'answer': 'No relevant information found in the dataset.',
                'sources': [],
                'confidence': 0.0
            }
        
        context = self.get_context_for_query(query, top_k=5)
        
        if use_llm:
            answer = self._generate_with_llm(query, context)
        else:
            title_parts = []
            for i, source in enumerate(sources[:3], 1):
                title_parts.append(f"Point {i}: {source['text'][:100]}...")
            answer = "\n\n".join(title_parts)
        
        return self.format_response(answer, sources)
    
    def _generate_with_llm(self, query, context):
        """Generate answer using LLM (placeholder)."""
        prompt = f"""Based on this trading content:

{context}

Answer this question: {query}

Provide a clear, specific answer based on the content above."""
        return prompt
    
    def get_statistics(self):
        """Get dataset statistics."""
        return {
            'total_segments': len(self.segments) if self.segments is not None else 0,
            'total_frames': len(self.dataset.get('frames', [])) if self.dataset else 0,
            'total_transcript_length': len(self.transcript.get('text', '')) if self.transcript else 0,
            'dataset_dir': str(self.dataset_dir)
        }


# Convenience helpers
def initialize_rag(dataset_dir=None):
    """Initialize and return RAG engine"""
    rag = RAGEngine(dataset_dir)
    rag.load_models()
    rag.load_dataset()
    return rag


def search_dataset(query, dataset_dir=None, top_k=5):
    """Quick search without full initialization"""
    rag = initialize_rag(dataset_dir)
    return rag.semantic_search(query, top_k)
