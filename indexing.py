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

csv_root = None
for root, dirs, files in os.walk(resume_path):
    if '01_people.csv' in files and '04_experience.csv' in files:
        csv_root = root
        break

if not csv_root:
    raise FileNotFoundError("Could not find resume dataset CSV files in the downloaded dataset.")

people_df = pd.read_csv(os.path.join(csv_root, '01_people.csv'))

abilities_df = pd.read_csv(os.path.join(csv_root, '02_abilities.csv'))
education_df = pd.read_csv(os.path.join(csv_root, '03_education.csv'))
experience_df = pd.read_csv(os.path.join(csv_root, '04_experience.csv'))
person_skills_df = pd.read_csv(os.path.join(csv_root, '05_person_skills.csv'))
skills_df = pd.read_csv(os.path.join(csv_root, '06_skills.csv'))

# === Process resumes (aggregate and merge) ===
experience_df["experience_text"] = (
    "Title: " + experience_df["title"].fillna("N/A") +
    ", Firm: " + experience_df["firm"].fillna("N/A") +
    ", Location: " + experience_df["location"].fillna("N/A") +
    ", Dates: " + experience_df["start_date"].fillna("N/A") + " to " + experience_df["end_date"].fillna("N/A")
)
experience_summary = (
    experience_df.groupby("person_id")["experience_text"]
    .apply(lambda rows: "\n".join(rows))
    .reset_index()
)

education_df["education_text"] = "Program: " + education_df["program"].fillna("N/A") + ", Institution: " + education_df["institution"].fillna("N/A")
education_summary = education_df.groupby('person_id')['education_text'].apply(lambda x: '\n'.join(x)).reset_index()

abilities_summary = abilities_df.groupby('person_id')['ability'].apply(lambda x: ', '.join(x.fillna('N/A').astype(str))).reset_index()

# Skills are already in person_skills_df, no need to merge
skills_summary = person_skills_df.groupby('person_id')['skill'].apply(lambda x: ', '.join(x.fillna('N/A').astype(str))).reset_index()

resumes_df = pd.merge(people_df, experience_summary, on='person_id', how='left')
resumes_df = pd.merge(resumes_df, education_summary, on='person_id', how='left')
resumes_df = pd.merge(resumes_df, abilities_summary, on='person_id', how='left')
resumes_df = pd.merge(resumes_df, skills_summary, on='person_id', how='left')

# === Create comprehensive text for embedding ===
# Concatenate information in the specified order: people, ability, skills, experience, education
people_info = (
    "Name: " + resumes_df['name'].fillna('N/A') + "\n" +
    "Email: " + resumes_df['email'].fillna('N/A') + "\n" +
    "Phone: " + resumes_df['phone'].fillna('N/A') + "\n" +
    "LinkedIn: " + resumes_df['linkedin'].fillna('N/A')
)

resumes_df['text'] = (
    people_info + "\n\n" +
    "Abilities: " + resumes_df['ability'].fillna('None') + "\n\n" +
    "Skills: " + resumes_df['skill'].fillna('None') + "\n\n" +
    "Experience:\n" + resumes_df['experience_text'].fillna('None') + "\n\n" +
    "Education:\n" + resumes_df['education_text'].fillna('None')
)

resume_texts = resumes_df[['person_id', 'text']].copy()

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
# Convert to float32 for FAISS compatibility
embeddings_float32 = resume_embeddings.astype(np.float32)
index.add(embeddings_float32)

try:
    faiss.write_index(index, "resume_index_all_info.faiss")
    print("FAISS index saved as resume_index_all_info.faiss")
except Exception as e:
    print("Failed to save FAISS index:", e)

# === Save resume IDs for later matching ===
resume_ids = resume_texts["person_id"].tolist()
with open("resume_ids.json", "w") as f:
    json.dump(resume_ids, f)
print("Saved resume_ids to resume_ids.json")
