import os
import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CustomResumeSearchEngine:
    def __init__(self, index_path="custom_resume_index.faiss", 
                 metadata_path="custom_resume_metadata.json"):
        """
        Initialize the custom search engine with pre-built index and resume data.
        
        Args:
            index_path: Path to the FAISS index file
            metadata_path: Path to the metadata JSON file
        """
        self.index_path = index_path
        self.metadata_path = metadata_path
        self.model = None
        self.index = None
        self.metadata = None
        self.resumes_data = None
        
        # Load the system
        self._load_system()
    
    def _load_system(self):
        """Load the embedding model, FAISS index, and metadata."""
        try:
            # Load metadata first to get model info
            with open(self.metadata_path, 'r', encoding='utf-8') as f:
                self.metadata = json.load(f)
            
            # Load embedding model
            model_name = self.metadata.get('embedding_model', 'BAAI/bge-large-en-v1.5')
            logger.info(f"Loading embedding model: {model_name}")
            self.model = SentenceTransformer(model_name)
            
            # Load FAISS index
            self.index = faiss.read_index(self.index_path)
            
            # Load resume data
            self.resumes_data = self.metadata.get('resumes', [])
            
            logger.info(f"System loaded successfully!")
            logger.info(f"Model: {model_name}")
            logger.info(f"Total resumes: {len(self.resumes_data)}")
            logger.info(f"Index vectors: {self.index.ntotal}")
            
        except Exception as e:
            logger.error(f"Failed to load system: {e}")
            raise
    
    def search_resumes(self, job_description: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for resumes matching the job description.
        
        Args:
            job_description: The job description to search for
            top_k: Number of top results to return
            
        Returns:
            List of matching resume results
        """
        if not self.model or not self.index:
            raise ValueError("Search engine not properly initialized")
        
        logger.info(f"Searching for: {job_description[:100]}...")
        
        # Encode job description
        job_vector = self.model.encode([job_description], convert_to_numpy=True)
        
        # Search in FAISS index
        distances, indices = self.index.search(job_vector.astype(np.float32), top_k)
        
        # Get matched resume data
        results = []
        for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
            if idx < len(self.resumes_data):
                resume_data = self.resumes_data[idx].copy()
                
                # Add search metadata
                resume_data['similarity_score'] = float(1 / (1 + distance))  # Convert distance to similarity
                resume_data['rank'] = i + 1
                resume_data['distance'] = float(distance)
                
                # Add preview of text (first 800 characters)
                resume_data['text_preview'] = resume_data['text'][:800] + "..." if len(resume_data['text']) > 800 else resume_data['text']
                
                results.append(resume_data)
        
        logger.info(f"Found {len(results)} results")
        return results
    
    def get_resume_details(self, file_id: int) -> Dict[str, Any]:
        """
        Get detailed information for a specific resume.
        
        Args:
            file_id: The file ID of the resume
            
        Returns:
            Detailed resume information
        """
        for resume in self.resumes_data:
            if resume['file_id'] == file_id:
                return resume
        
        raise ValueError(f"Resume with file_id {file_id} not found")
    
    def get_system_info(self) -> Dict[str, Any]:
        """
        Get information about the loaded system.
        
        Returns:
            System information
        """
        return {
            'embedding_model': self.metadata.get('embedding_model', 'Unknown'),
            'total_resumes': len(self.resumes_data) if self.resumes_data else 0,
            'embedding_dimension': self.metadata.get('embedding_dimension', 0),
            'index_vectors': self.index.ntotal if self.index else 0,
            'index_path': self.index_path,
            'metadata_path': self.metadata_path
        }

# Example usage
if __name__ == "__main__":
    # Initialize search engine
    try:
        search_engine = CustomResumeSearchEngine()
        
        # Get system info
        info = search_engine.get_system_info()
        print("System Info:", info)
        
        # Example search
        job_description = """
        We are looking for a software engineer with experience in Python, 
        machine learning, and web development. The ideal candidate has 
        3+ years of experience, familiarity with cloud platforms, and 
        strong problem-solving skills.
        """
        
        results = search_engine.search_resumes(job_description, top_k=3)
        
        print(f"\nFound {len(results)} results:")
        for result in results:
            print(f"\nRank {result['rank']}: {result['file_name']} (Score: {result['similarity_score']:.3f})")
            print(f"File Type: {result['file_type']}")
            print(f"Text Length: {result['text_length']} characters")
            print(f"Preview: {result['text_preview']}")
            print("---")
            
    except Exception as e:
        print(f"Error: {e}")
