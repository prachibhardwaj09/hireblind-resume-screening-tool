import spacy
import re
import uuid

try:
    nlp = spacy.load("en_core_web_sm")
except:
    from spacy.cli import download
    download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")


def generate_candidate_id():
    return "CAND-" + str(uuid.uuid4())[:6].upper()


# 🔒 Important tech keywords (protect these)
TECH_KEYWORDS = [
    "Python", "Java", "C", "C++", "JavaScript", "HTML", "CSS",
    "SQL", "MongoDB", "MySQL", "Pandas", "NumPy",
    "Spark", "Hadoop", "Databricks", "Azure", "Power BI",
    "DBMS", "Operating Systems", "Computer Networks"
]


def anonymize_text(text: str) -> str:
    if not text or not text.strip():
        return "No content extracted."

    candidate_id = generate_candidate_id()

    # -----------------------------
    # 1. PROTECT TECH WORDS
    # -----------------------------
    protected = {}
    for i, word in enumerate(TECH_KEYWORDS):
        token = f"__TECH_{i}__"
        protected[token] = word
        text = re.sub(rf'\b{re.escape(word)}\b', token, text, flags=re.I)

    # -----------------------------
    # 2. REMOVE EMAIL / PHONE / LINKS
    # -----------------------------
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b', '', text)
    text = re.sub(r'(\+91[\-\s]?)?[6-9]\d{9}', '', text)
    text = re.sub(r'https?://\S+|www\.\S+', '', text)

    # -----------------------------
    # 3. REMOVE NAME (HEADER)
    # -----------------------------
    lines = text.split("\n")
    if len(lines) > 0:
        lines[0] = ""
    text = "\n".join(lines)

    # -----------------------------
    # 4. SAFE NER (STRICT)
    # -----------------------------
    doc = nlp(text)
    for ent in doc.ents:
        # Only remove PERSON with strong confidence (2+ words)
        if ent.label_ == "PERSON" and len(ent.text.split()) >= 2:
            text = text.replace(ent.text, "")

    # -----------------------------
    # 5. RESTORE TECH WORDS
    # -----------------------------
    for token, word in protected.items():
        text = text.replace(token, word)

    # -----------------------------
    # 6. CLEAN FORMAT
    # -----------------------------
    text = re.sub(r'\s+', ' ', text).strip()

    # -----------------------------
    # 7. FINAL OUTPUT
    # -----------------------------
    return f"Candidate ID: {candidate_id}\n\n{text}"