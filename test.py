import kagglehub
import pandas as pd
import os
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from tqdm import tqdm
import json

# === Download and load resume dataset ===
resume_path = kagglehub.dataset_download("suriyaganesh/resume-dataset-structured")
resume_file = None
for root, dirs, files in os.walk(resume_path):
    for file in files:
        if file.endswith(".csv"):
            resume_file = os.path.join(root, file)
resumes_df = pd.read_csv(resume_file)

# === Download and load job dataset ===
job_path = kagglehub.dataset_download("arshkon/linkedin-job-postings")
job_file = None
for root, dirs, files in os.walk(job_path):
    for file in files:
        if file.endswith(".csv"):
            job_file = os.path.join(root, file)
# Assume the correct file is pre-downloaded as 'postings.csv'
jobs_df = pd.read_csv('postings.csv')

# === Process resumes (group by person_id) ===
resumes_df["experience_text"] = (
    resumes_df["title"].fillna("") + ", " +
    resumes_df["firm"].fillna("") + ", " +
    resumes_df["location"].fillna("") + ", " +
    resumes_df["start_date"].fillna("") + " to " + resumes_df["end_date"].fillna("")
)
resume_texts = (
    resumes_df.groupby("person_id")["experience_text"]
    .apply(lambda rows: "\n".join(rows))
    .reset_index()
    .rename(columns={"experience_text": "text"})
)

# === Process jobs ===
if 'requirements' not in jobs_df.columns:
    jobs_df['requirements'] = ""
jobs_df["text"] = (
    jobs_df["title"].fillna("") + "\n" +
    jobs_df["description"].fillna("") + "\n" +
    "Experience Level: " + jobs_df["formatted_experience_level"].fillna("") + "\n" +
    "Skills: " + jobs_df["skills_desc"].fillna("") + "\n" +
    "Work Type: " + jobs_df["formatted_work_type"].fillna("") + "\n" +
    "Location: " + jobs_df["location"].fillna("")
)

# === Load embedding model ===
model = SentenceTransformer('BAAI/bge-base-en-v1.5')

# === Embed resumes in batches ===
resume_embeddings = []
batch_size = 128
resume_texts_list = resume_texts["text"].tolist()

for i in tqdm(range(0, len(resume_texts_list), batch_size), desc="Embedding resumes"):
    batch = resume_texts_list[i:i+batch_size]
    embeddings = model.encode(batch, convert_to_numpy=True)
    resume_embeddings.append(embeddings)
resume_embeddings = np.vstack(resume_embeddings)

# === Build and save FAISS index ===
dimension = resume_embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(resume_embeddings)

try:
    faiss.write_index(index, "resume_index.faiss")
    print("FAISS index saved as resume_index.faiss")
except Exception as e:
    print("Failed to save FAISS index:", e)

# === Save resume IDs for later matching ===
resume_ids = resume_texts["person_id"].tolist()
with open("resume_ids.json", "w") as f:
    json.dump(resume_ids, f)
print("Saved resume_ids to resume_ids.json")
