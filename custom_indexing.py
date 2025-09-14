import os
import json
import pandas as pd
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from tqdm import tqdm
import PyPDF2
import pdfplumber
from typing import List, Dict, Any
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CustomResumeIndexer:
    def __init__(self, embedding_model_name="BAAI/bge-large-en-v1.5"):
        """
        Initialize the custom resume indexer with a larger embedding model.
        
        Args:
            embedding_model_name: Name of the sentence transformer model to use
        """
        self.embedding_model_name = embedding_model_name
        self.model = None
        self.resumes_data = []
        self.embeddings = None
        self.index = None
        
    def load_model(self):
        """Load the embedding model."""
        logger.info(f"Loading embedding model: {self.embedding_model_name}")
        self.model = SentenceTransformer(self.embedding_model_name)
        logger.info("Model loaded successfully!")
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        Extract text from a PDF file using multiple methods for better accuracy.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Extracted text content
        """
        text = ""
        
        # Method 1: Try pdfplumber first (better for complex layouts)
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            logger.warning(f"pdfplumber failed for {pdf_path}: {e}")
        
        # Method 2: Fallback to PyPDF2 if pdfplumber fails
        if not text.strip():
            try:
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
            except Exception as e:
                logger.error(f"PyPDF2 also failed for {pdf_path}: {e}")
        
        return text.strip()
    
    def extract_text_from_file(self, file_path: str) -> str:
        """
        Extract text from a file (PDF or text file).
        
        Args:
            file_path: Path to the file
            
        Returns:
            Extracted text content
        """
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == '.pdf':
            return self.extract_text_from_pdf(file_path)
        elif file_ext in ['.txt', '.md']:
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    return file.read()
            except UnicodeDecodeError:
                # Try with different encoding
                with open(file_path, 'r', encoding='latin-1') as file:
                    return file.read()
        else:
            logger.warning(f"Unsupported file type: {file_ext}")
            return ""
    
    def process_resume_folder(self, folder_path: str) -> List[Dict[str, Any]]:
        """
        Process all resume files in a folder.
        
        Args:
            folder_path: Path to the folder containing resume files
            
        Returns:
            List of processed resume data
        """
        logger.info(f"Processing resume folder: {folder_path}")
        
        if not os.path.exists(folder_path):
            raise FileNotFoundError(f"Folder not found: {folder_path}")
        
        resumes_data = []
        supported_extensions = ['.pdf', '.txt', '.md']
        
        # Get all files in the folder
        files = []
        for root, dirs, filenames in os.walk(folder_path):
            for filename in filenames:
                file_path = os.path.join(root, filename)
                file_ext = os.path.splitext(filename)[1].lower()
                if file_ext in supported_extensions:
                    files.append(file_path)
        
        if not files:
            raise ValueError(f"No supported resume files found in {folder_path}")
        
        logger.info(f"Found {len(files)} resume files to process")
        
        # Process each file
        for i, file_path in enumerate(tqdm(files, desc="Processing resumes")):
            try:
                text_content = self.extract_text_from_file(file_path)
                
                if not text_content.strip():
                    logger.warning(f"No text extracted from {file_path}")
                    continue
                
                # Create resume data entry
                resume_data = {
                    'file_id': i,
                    'file_name': os.path.basename(file_path),
                    'file_path': file_path,
                    'text': text_content,
                    'text_length': len(text_content),
                    'file_type': os.path.splitext(file_path)[1].lower()
                }
                
                resumes_data.append(resume_data)
                logger.info(f"Processed: {resume_data['file_name']} ({resume_data['text_length']} chars)")
                
            except Exception as e:
                logger.error(f"Error processing {file_path}: {e}")
                continue
        
        logger.info(f"Successfully processed {len(resumes_data)} resumes")
        return resumes_data
    
    def create_embeddings(self, batch_size: int = 32) -> np.ndarray:
        """
        Create embeddings for all resume texts.
        
        Args:
            batch_size: Batch size for embedding generation
            
        Returns:
            Numpy array of embeddings
        """
        if not self.model:
            self.load_model()
        
        if not self.resumes_data:
            raise ValueError("No resume data to embed. Process resumes first.")
        
        logger.info(f"Creating embeddings for {len(self.resumes_data)} resumes")
        
        texts = [resume['text'] for resume in self.resumes_data]
        embeddings = []
        
        # Process in batches to manage memory
        for i in tqdm(range(0, len(texts), batch_size), desc="Creating embeddings"):
            batch = texts[i:i+batch_size]
            batch_embeddings = self.model.encode(batch, convert_to_numpy=True)
            embeddings.append(batch_embeddings)
        
        self.embeddings = np.vstack(embeddings)
        logger.info(f"Created embeddings with shape: {self.embeddings.shape}")
        return self.embeddings
    
    def build_faiss_index(self) -> faiss.Index:
        """
        Build FAISS index from embeddings.
        
        Returns:
            FAISS index
        """
        if self.embeddings is None:
            raise ValueError("No embeddings available. Create embeddings first.")
        
        logger.info("Building FAISS index...")
        
        dimension = self.embeddings.shape[1]
        index = faiss.IndexFlatL2(dimension)
        
        # Convert to float32 for FAISS compatibility
        embeddings_float32 = self.embeddings.astype(np.float32)
        index.add(embeddings_float32)
        
        self.index = index
        logger.info(f"FAISS index built with {index.ntotal} vectors")
        return index
    
    def save_index(self, index_path: str = "custom_resume_index.faiss", 
                   metadata_path: str = "custom_resume_metadata.json"):
        """
        Save the FAISS index and metadata.
        
        Args:
            index_path: Path to save the FAISS index
            metadata_path: Path to save the metadata
        """
        if self.index is None:
            raise ValueError("No index to save. Build index first.")
        
        # Save FAISS index
        faiss.write_index(self.index, index_path)
        logger.info(f"FAISS index saved to {index_path}")
        
        # Save metadata
        metadata = {
            'embedding_model': self.embedding_model_name,
            'total_resumes': len(self.resumes_data),
            'embedding_dimension': self.embeddings.shape[1],
            'resumes': self.resumes_data
        }
        
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Metadata saved to {metadata_path}")
    
    def index_folder(self, folder_path: str, 
                     index_path: str = "custom_resume_index.faiss",
                     metadata_path: str = "custom_resume_metadata.json",
                     batch_size: int = 32) -> Dict[str, Any]:
        """
        Complete indexing pipeline for a folder of resumes.
        
        Args:
            folder_path: Path to folder containing resume files
            index_path: Path to save the FAISS index
            metadata_path: Path to save the metadata
            batch_size: Batch size for embedding generation
            
        Returns:
            Dictionary with indexing results
        """
        logger.info("Starting complete indexing pipeline...")
        
        # Step 1: Process resumes
        self.resumes_data = self.process_resume_folder(folder_path)
        
        # Step 2: Create embeddings
        self.create_embeddings(batch_size=batch_size)
        
        # Step 3: Build FAISS index
        self.build_faiss_index()
        
        # Step 4: Save everything
        self.save_index(index_path, metadata_path)
        
        result = {
            'total_resumes': len(self.resumes_data),
            'embedding_model': self.embedding_model_name,
            'embedding_dimension': self.embeddings.shape[1],
            'index_path': index_path,
            'metadata_path': metadata_path,
            'success': True
        }
        
        logger.info("Indexing pipeline completed successfully!")
        return result

# Example usage
if __name__ == "__main__":
    # Initialize indexer
    indexer = CustomResumeIndexer()
    
    # Example: Index resumes from a folder
    folder_path = "resume_folder"  # Replace with your folder path
    
    try:
        result = indexer.index_folder(folder_path)
        print("Indexing completed successfully!")
        print(f"Results: {result}")
    except Exception as e:
        print(f"Indexing failed: {e}")
