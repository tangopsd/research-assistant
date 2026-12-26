from sentence_transformers import SentenceTransformer, util
from search import search_arxiv

model = SentenceTransformer("all-MiniLM-L6-v2")  # small, runs on a laptop

def rank_papers(question, papers):
    question_vec = model.encode(question)
    paper_vecs = model.encode([p["content"] for p in papers])
    scores = util.cos_sim(question_vec, paper_vecs)[0]

    for paper, score in zip(papers, scores):
        paper["score"] = float(score)

    return sorted(papers, key=lambda p: p["score"], reverse=True)

if __name__ == "__main__":
    question = "How do papers reduce the dimensions of multimodal embeddings?"
    papers = search_arxiv("multimodal embedding dimensionality reduction")
    for p in rank_papers(question, papers):
        print(round(p["score"], 3), p["title"])