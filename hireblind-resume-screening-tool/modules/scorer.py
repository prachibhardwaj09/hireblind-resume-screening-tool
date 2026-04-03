from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def score_resume(resume, job_desc):
    docs = [resume, job_desc]

    tfidf = TfidfVectorizer()
    matrix = tfidf.fit_transform(docs)

    score = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]

    reason = []
    if "python" in resume.lower():
        reason.append("Python ✓")
    if "sql" in resume.lower():
        reason.append("SQL ✓")
    if "developer" in resume.lower():
        reason.append("Developer ✓")

    return round(score * 100, 2), ", ".join(reason)