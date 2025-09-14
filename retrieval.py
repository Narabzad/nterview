import os
import json
import pandas as pd
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
import kagglehub
from tqdm import tqdm

class ResumeSearchEngine:
    def __init__(self, index_path="resume_index_all_info.faiss", resume_ids_path="resume_ids.json"):
        """Initialize the search engine with pre-built index and resume data."""
        self.model = SentenceTransformer('BAAI/bge-base-en-v1.5')
        
        # Load FAISS index
        self.index = faiss.read_index(index_path)
        
        # Load resume IDs
        with open(resume_ids_path, "r") as f:
            self.resume_ids = json.load(f)
        
        # Load and process resume dataset
        self._load_resume_data()
    
    def _load_resume_data(self):
        """Load and process the resume dataset."""
        # Download dataset
        resume_path = kagglehub.dataset_download("suriyaganesh/resume-dataset-structured")
        
        # Find CSV files
        csv_root = None
        for root, dirs, files in os.walk(resume_path):
            if '01_people.csv' in files and '04_experience.csv' in files:
                csv_root = root
                break
        
        if not csv_root:
            raise FileNotFoundError("Could not find resume dataset CSV files.")
        
        # Load CSV files
        self.people_df = pd.read_csv(os.path.join(csv_root, '01_people.csv'))
        self.abilities_df = pd.read_csv(os.path.join(csv_root, '02_abilities.csv'))
        self.education_df = pd.read_csv(os.path.join(csv_root, '03_education.csv'))
        self.experience_df = pd.read_csv(os.path.join(csv_root, '04_experience.csv'))
        self.person_skills_df = pd.read_csv(os.path.join(csv_root, '05_person_skills.csv'))
        self.skills_df = pd.read_csv(os.path.join(csv_root, '06_skills.csv'))
        
        print("Resume data loaded successfully!")
    
    def get_person_details(self, person_id):
        """Get comprehensive details for a specific person."""
        # Basic info
        person_info = self.people_df[self.people_df['person_id'] == person_id].iloc[0].to_dict()
        
        # Experience
        experience_df = self.experience_df[self.experience_df['person_id'] == person_id]
        experience = experience_df.to_dict('records') if not experience_df.empty else []
        
        # Education
        education_df = self.education_df[self.education_df['person_id'] == person_id]
        education = education_df.to_dict('records') if not education_df.empty else []
        
        # Abilities
        abilities_series = self.abilities_df[self.abilities_df['person_id'] == person_id]['ability']
        abilities = abilities_series.fillna('').tolist() if not abilities_series.empty else []
        
        # Skills
        skills_series = self.person_skills_df[self.person_skills_df['person_id'] == person_id]['skill']
        skills = skills_series.fillna('').tolist() if not skills_series.empty else []
        
        return {
            'person_info': person_info,
            'experience': experience,
            'education': education,
            'abilities': abilities,
            'skills': skills
        }
    
    def search_resumes(self, job_description, top_k=5):
        """Search for resumes matching the job description."""
        # Encode job description
        job_vector = self.model.encode([job_description], convert_to_numpy=True)
        
        # Search in FAISS index
        distances, indices = self.index.search(job_vector.astype(np.float32), top_k)
        
        # Get matched person IDs
        matched_person_ids = [self.resume_ids[i] for i in indices[0]]
        
        # Get detailed information for each match
        results = []
        for i, person_id in enumerate(matched_person_ids):
            try:
                person_details = self.get_person_details(person_id)
                person_details['similarity_score'] = float(1 / (1 + distances[0][i]))  # Convert distance to similarity
                person_details['rank'] = i + 1
                results.append(person_details)
            except Exception as e:
                print(f"Error getting details for person {person_id}: {e}")
                continue
        
        return results

# Example usage
if __name__ == "__main__":
    # Initialize search engine
    search_engine = ResumeSearchEngine()
    
    # Example search
    job_description = """
    We are looking for a data scientist with experience in Python, machine learning,
    and large-scale data processing. The ideal candidate has 3+ years in industry,
    familiarity with cloud platforms like AWS or GCP, and good communication skills.
    """
    
    results = search_engine.search_resumes(job_description, top_k=3)
    
    for result in results:
        print(f"Rank {result['rank']}: {result['person_info']['name']} (Score: {result['similarity_score']:.3f})")
        print(f"Email: {result['person_info']['email']}")
        print(f"Skills: {', '.join(result['skills'][:5])}")  # Show first 5 skills
        print("---")
