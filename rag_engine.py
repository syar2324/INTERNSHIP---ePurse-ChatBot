"""
RAG Engine - Knowledge Base Search with Vector Embeddings
Uses FAISS + SentenceTransformers for accurate KB retrieval
"""

import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Tuple
import pickle
import os

class RAGEngine:
    def __init__(self, kb_file: str = "saudi_wallet_kb.json"):
        print("[RAG] Initializing RAG Engine...")
        
        # Load embedding model (FREE, runs locally)
        print("[RAG] Loading embedding model: all-MiniLM-L6-v2...")
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Load knowledge base
        with open(kb_file, 'r', encoding='utf-8') as f:
            self.kb = json.load(f)
        
        # Prepare KB chunks
        self.kb_chunks = []
        self.chunk_metadata = []
        self._prepare_kb_chunks()
        
        # Build or load FAISS index
        self.index_file = "faiss_index.pkl"
        self.metadata_file = "kb_metadata.pkl"
        
        if os.path.exists(self.index_file) and os.path.exists(self.metadata_file):
            print("[RAG] Loading existing FAISS index...")
            self._load_index()
        else:
            print("[RAG] Building FAISS index...")
            self._build_index()
        
        print(f"[RAG] ✅ Ready! {len(self.kb_chunks)} KB chunks indexed")
    
    def _prepare_kb_chunks(self):
        """Convert KB into searchable chunks"""
        
        # Process entities
        for entity_key, entity_data in self.kb.get('entities', {}).items():
            entity_name = entity_data.get('name', entity_key)
            entity_desc = entity_data.get('description', '')
            
            # Add entity overview
            chunk_text = f"{entity_name}: {entity_desc}"
            self.kb_chunks.append(chunk_text)
            self.chunk_metadata.append({
                'type': 'entity_overview',
                'entity': entity_key,
                'name': entity_name
            })
            
            # Process features
            for feature_key, feature_data in entity_data.get('features', {}).items():
                feature_name = feature_data.get('name', feature_key)
                feature_desc = feature_data.get('description', '')
                
                # Feature overview
                chunk_text = f"{entity_name} - {feature_name}: {feature_desc}"
                self.kb_chunks.append(chunk_text)
                self.chunk_metadata.append({
                    'type': 'feature',
                    'entity': entity_key,
                    'feature': feature_key,
                    'name': feature_name
                })
                
                # How-to steps
                if 'how_to' in feature_data:
                    steps = feature_data['how_to']
                    if isinstance(steps, list):
                        steps_text = f"How to {feature_name}: " + " ".join(steps)
                        self.kb_chunks.append(steps_text)
                        self.chunk_metadata.append({
                            'type': 'how_to',
                            'entity': entity_key,
                            'feature': feature_key,
                            'name': feature_name
                        })
                
                # FAQs
                if 'faqs' in feature_data:
                    for faq in feature_data['faqs']:
                        q = faq.get('q', '')
                        a = faq.get('a', '')
                        faq_text = f"Q: {q} A: {a}"
                        self.kb_chunks.append(faq_text)
                        self.chunk_metadata.append({
                            'type': 'faq',
                            'entity': entity_key,
                            'feature': feature_key,
                            'question': q
                        })
        
        # Process general info
        general_info = self.kb.get('general_info', {})
        for key, value in general_info.items():
            if isinstance(value, dict):
                chunk_text = f"{key}: {json.dumps(value)}"
            elif isinstance(value, list):
                chunk_text = f"{key}: {', '.join(map(str, value))}"
            else:
                chunk_text = f"{key}: {value}"
            
            self.kb_chunks.append(chunk_text)
            self.chunk_metadata.append({
                'type': 'general_info',
                'key': key
            })
    
    def _build_index(self):
        """Build FAISS vector index"""
        # Generate embeddings
        print("[RAG] Generating embeddings...")
        embeddings = self.embedder.encode(self.kb_chunks, show_progress_bar=True)
        embeddings = np.array(embeddings).astype('float32')
        
        # Normalize for cosine similarity
        faiss.normalize_L2(embeddings)
        
        # Create FAISS index
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dimension)  # Inner product = cosine similarity
        self.index.add(embeddings)
        
        # Save index
        self._save_index()
        
        print(f"[RAG] ✅ Index built: {self.index.ntotal} vectors")
    
    def _save_index(self):
        """Save FAISS index and metadata"""
        with open(self.index_file, 'wb') as f:
            pickle.dump(faiss.serialize_index(self.index), f)
        
        with open(self.metadata_file, 'wb') as f:
            pickle.dump({
                'chunks': self.kb_chunks,
                'metadata': self.chunk_metadata
            }, f)
        
        print("[RAG] Index saved to disk")
    
    def _load_index(self):
        """Load FAISS index and metadata"""
        with open(self.index_file, 'rb') as f:
            self.index = faiss.deserialize_index(pickle.load(f))
        
        with open(self.metadata_file, 'rb') as f:
            data = pickle.load(f)
            self.kb_chunks = data['chunks']
            self.chunk_metadata = data['metadata']
        
        print("[RAG] Index loaded from disk")
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Search KB using semantic similarity
        Returns top_k most relevant chunks
        """
        # Generate query embedding
        query_embedding = self.embedder.encode([query])
        query_embedding = np.array(query_embedding).astype('float32')
        faiss.normalize_L2(query_embedding)
        
        # Search
        scores, indices = self.index.search(query_embedding, top_k)
        
        # Prepare results
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.kb_chunks):
                results.append({
                    'text': self.kb_chunks[idx],
                    'metadata': self.chunk_metadata[idx],
                    'score': float(score),
                    'confidence': 'high' if score > 0.7 else 'medium' if score > 0.5 else 'low'
                })
        
        return results
    
    def get_context_for_llm(self, query: str, max_chunks: int = 3) -> str:
        """
        Get relevant context to inject into LLM prompt
        """
        results = self.search(query, top_k=max_chunks)
        
        if not results:
            return "No relevant information found in knowledge base."
        
        context = "Relevant information from ePurse knowledge base:\n\n"
        for i, result in enumerate(results, 1):
            context += f"{i}. {result['text']}\n"
        
        return context
    
    def is_answerable(self, query: str, threshold: float = 0.5) -> bool:
        """
        Check if query can be answered from KB
        """
        results = self.search(query, top_k=1)
        if results and results[0]['score'] >= threshold:
            return True
        return False


# Test RAG engine
if __name__ == "__main__":
    print("="*70)
    print("TESTING RAG ENGINE")
    print("="*70)
    
    rag = RAGEngine()
    
    test_queries = [
        "How do I send money?",
        "What are the transaction limits?",
        "How to add nominee?",
        "Which banks are supported?",
        "How to pay electricity bill?"
    ]
    
    print("\n" + "="*70)
    print("TESTING SEMANTIC SEARCH")
    print("="*70)
    
    for query in test_queries:
        print(f"\n🔍 Query: {query}")
        results = rag.search(query, top_k=3)
        
        for i, result in enumerate(results, 1):
            print(f"\n  {i}. Score: {result['score']:.3f} | Confidence: {result['confidence']}")
            print(f"     {result['text'][:150]}...")
            print(f"     Metadata: {result['metadata']}")
    
    print("\n" + "="*70)
    print("✅ RAG ENGINE WORKING!")
    print("="*70)
