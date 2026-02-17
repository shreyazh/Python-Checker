from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

model = SentenceTransformer("all-MiniLM-L6-v2")

SIMILARITY_THRESHOLD = 0.65

def compute_skill_gap(resume_skills, market_skills, skill_frequency):

    if not resume_skills or not market_skills:
        return []

    resume_embeddings = model.encode(resume_skills)
    market_embeddings = model.encode(market_skills)

    similarity_matrix = cosine_similarity(market_embeddings, resume_embeddings)

    gap_scores = []

    for i, skill in enumerate(market_skills):
        max_similarity = np.max(similarity_matrix[i])

        if max_similarity < SIMILARITY_THRESHOLD:
            frequency_weight = skill_frequency.get(skill, 1)
            final_score = frequency_weight * (1 - max_similarity)

            gap_scores.append((skill, round(final_score, 3)))

    gap_scores.sort(key=lambda x: x[1], reverse=True)

    return gap_scores
