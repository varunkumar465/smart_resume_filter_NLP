import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ─────────────────────────────────────
# TECH SKILL DATABASE
# ─────────────────────────────────────

TECH_SKILLS = {

    # programming languages
    "python",
    "java",
    "c",
    "c++",
    "c#",
    "javascript",
    "typescript",
    "php",
    "ruby",
    "go",

    # frameworks
    "django",
    "flask",
    "fastapi",
    "spring",
    "react",
    "angular",
    "vue",

    # databases
    "mysql",
    "postgresql",
    "mongodb",
    "sqlite",
    "oracle",

    # cloud / devops
    "aws",
    "azure",
    "gcp",
    "docker",
    "kubernetes",
    "jenkins",
    "git",
    "github",

    # backend
    "rest api",
    "restful api",
    "graphql",
    "microservices",

    # ai / data
    "machine learning",
    "deep learning",
    "nlp",
    "data science",

    # concepts
    "data structures",
    "algorithms",
    "oop",
    "problem solving",
    "debugging",

    # methodologies
    "agile",
    "scrum",
    "ci/cd"
}


# ─────────────────────────────────────
# STOPWORDS
# ─────────────────────────────────────

STOPWORDS = {

    "the", "a", "an", "is", "in", "on", "at", "to",
    "for", "of", "and", "or", "with", "as", "by",
    "from", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "do", "does",
    "did", "will", "would", "could", "should",
    "may", "might"
}


# ─────────────────────────────────────
# TEXT CLEANING
# ─────────────────────────────────────

def preprocess(text: str) -> str:

    text = text.lower()

    text = re.sub(
        r"[^a-z0-9+#.\s]",
        " ",
        text
    )

    words = text.split()

    cleaned = [

        word for word in words

        if (
            word not in STOPWORDS
            and len(word) > 1
        )
    ]

    return " ".join(cleaned)


# ─────────────────────────────────────
# SKILL EXTRACTION
# ─────────────────────────────────────

def extract_keywords(text: str) -> set:

    text = text.lower()

    text = re.sub(
        r"[^a-z0-9+#.\s]",
        " ",
        text
    )

    found = set()

    # multi-word skills
    for skill in TECH_SKILLS:

        if " " in skill:

            if skill in text:
                found.add(skill)

    # single-word skills
    words = set(text.split())

    for skill in TECH_SKILLS:

        if " " not in skill:

            if skill in words:
                found.add(skill)

    return found


# ─────────────────────────────────────
# TF-IDF SIMILARITY
# ─────────────────────────────────────

def tfidf_score(
    resume_text: str,
    jd_text: str
) -> float:

    if (
        not resume_text.strip()
        or not jd_text.strip()
    ):
        return 0.0

    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2)
    )

    matrix = vectorizer.fit_transform([
        jd_text,
        resume_text
    ])

    similarity = cosine_similarity(
        matrix[0],
        matrix[1]
    )[0][0]

    return float(similarity)


# ─────────────────────────────────────
# SKILL MATCHING
# ─────────────────────────────────────

def skill_match(
    resume_text: str,
    jd_text: str
) -> dict:

    jd_skills = extract_keywords(jd_text)

    resume_skills = extract_keywords(resume_text)

    matched = jd_skills & resume_skills

    missing = jd_skills - resume_skills

    extra = resume_skills - jd_skills

    score = 0.0

    if jd_skills:

        score = (
            len(matched)
            / len(jd_skills)
        ) * 100

    return {

        "score": round(score, 1),

        "matched": sorted(matched),

        "missing": sorted(missing),

        "extra": sorted(extra),

        "jd_skills": sorted(jd_skills)
    }


# ─────────────────────────────────────
# KEYWORD OVERLAP
# ─────────────────────────────────────

def keyword_overlap(
    resume_text: str,
    jd_text: str
) -> float:

    jd_words = set(
        preprocess(jd_text).split()
    )

    resume_words = set(
        preprocess(resume_text).split()
    )

    if not jd_words:
        return 0.0

    overlap = len(
        jd_words & resume_words
    )

    score = (
        overlap / len(jd_words)
    ) * 100

    return round(score, 1)


# ─────────────────────────────────────
# FINAL ATS SCORE ENGINE
# ─────────────────────────────────────

def compute_match_score(
    resume_text: str,
    jd_text: str
) -> dict:

    cleaned_resume = preprocess(
        resume_text
    )

    cleaned_jd = preprocess(
        jd_text
    )

    # TF-IDF
    tfidf = tfidf_score(
        cleaned_resume,
        cleaned_jd
    )

    # skill analysis
    skills = skill_match(
        resume_text,
        jd_text
    )

    # keyword overlap
    keyword_score = keyword_overlap(
        resume_text,
        jd_text
    )

    # final weighted score
    composite = (

        (tfidf * 0.45)

        +

        ((skills["score"] / 100) * 0.40)

        +

        ((keyword_score / 100) * 0.15)

    ) * 100

    composite = min(
        composite,
        100
    )

    return {

        "composite": round(
            composite,
            1
        ),

        "tfidf_pct": round(
            tfidf * 100,
            1
        ),

        "skill_pct": skills[
            "score"
        ],

        "keyword_pct": keyword_score,

        "matched_skills": skills[
            "matched"
        ],

        "missing_skills": skills[
            "missing"
        ],

        "extra_skills": skills[
            "extra"
        ],

        "jd_skills": skills[
            "jd_skills"
        ]
    }


# ─────────────────────────────────────
# TESTING
# ─────────────────────────────────────

if __name__ == "__main__":

    jd = """
    Looking for Python Developer with
    Django, FastAPI, Docker,
    Kubernetes, AWS and REST API skills.
    """

    resume = """
    Skilled in Python, Django,
    Flask, AWS, GitHub and APIs.
    """

    result = compute_match_score(
        resume,
        jd
    )

    print("\nFINAL RESULT:\n")

    for key, value in result.items():

        print(f"{key} : {value}")