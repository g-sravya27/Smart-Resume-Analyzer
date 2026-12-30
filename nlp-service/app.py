from flask import Flask, request, jsonify
from flask_cors import CORS
import re
import spacy

app = Flask(__name__)
CORS(app)

# Predefined datasets
DATASETS = {
    "Data Scientist": ["python", "machine learning", "pandas", "numpy", "sql", "scikit-learn", "deep learning", "tensorflow", "pytorch", "statistics", "data visualization", "tableau", "nlp", "predictive modeling"],
    "Web Developer": ["html", "css", "javascript", "react", "node.js", "mongodb", "express", "typescript", "git", "api", "rest", "frontend", "backend", "fullstack", "vue", "angular", "tailwind"],
    "Software Engineer": ["java", "c++", "dsa", "algorithms", "system design", "python", "oop", "sql", "git", "aws", "docker", "kubernetes", "agile", "problem solving", "ci/cd", "microservices"]
}

SKILL_ALIASES = {
    "python": ["python", "py"],
    "machine learning": ["machine learning", "machine-learning", "ml"],
    "pandas": ["pandas", "pd"],
    "numpy": ["numpy", "np"],
    "sql": ["sql", "database", "databases"],
    "scikit-learn": ["scikit learn", "scikit-learn", "scikit"],
    "deep learning": ["deep learning", "deep-learning", "deeplearning"],
    "tensorflow": ["tensorflow", "tf"],
    "pytorch": ["pytorch", "torch"],
    "statistics": ["statistics", "statistical"],
    "data visualization": ["data visualization", "data-visualization", "visualization"],
    "tableau": ["tableau", "tableau dashboard"],
    "nlp": ["nlp", "natural language processing"],
    "predictive modeling": ["predictive modeling", "predictive-modeling"],
    "html": ["html", "hypertext markup language"],
    "css": ["css", "cascading style sheets"],
    "javascript": ["javascript", "js"],
    "react": ["react", "reactjs"],
    "node.js": ["node js", "node.js", "nodejs"],
    "mongodb": ["mongodb", "mongo db"],
    "express": ["express", "expressjs"],
    "typescript": ["typescript", "ts"],
    "git": ["git", "github", "version control"],
    "api": ["api", "application programming interface", "rest api"],
    "rest": ["rest", "restful"],
    "frontend": ["frontend", "front end"],
    "backend": ["backend", "back end"],
    "fullstack": ["fullstack", "full stack", "full-stack"],
    "vue": ["vue", "vuejs"],
    "angular": ["angular", "angularjs"],
    "tailwind": ["tailwind", "tailwindcss"],
    "java": ["java", "jdk"],
    "c++": ["c++", "cpp", "c plus plus"],
    "dsa": ["dsa", "data structures", "algorithms"],
    "algorithms": ["algorithms", "algorithm"],
    "system design": ["system design", "system-design", "systemdesign"],
    "oop": ["oop", "object oriented programming"],
    "aws": ["aws", "amazon web services"],
    "docker": ["docker", "containerization"],
    "kubernetes": ["kubernetes", "k8s"],
    "agile": ["agile", "scrum"],
    "problem solving": ["problem solving", "problem-solving", "problem solving"],
    "ci/cd": ["ci cd", "ci/cd", "continuous integration", "continuous deployment"],
    "microservices": ["microservices", "microservices architecture"]
}

STOPWORDS = set(["a", "an", "the", "and", "or", "but", "if", "because", "as", "what", "which", "this", "that", "these", "those", "then", "just", "so", "than", "such", "both", "through", "about", "for", "is", "of", "while", "during", "to", "in", "on", "with", "by", "at"])

SIMILARITY_MATCH_THRESHOLD = 0.72
SIMILARITY_WEAK_THRESHOLD = 0.55
HIGH_PRIORITY_SKILLS = {
    "system design", "docker", "kubernetes", "aws", "machine learning",
    "python", "node.js", "java", "c++", "react", "javascript", "sql", "git",
    "microservices", "rest", "api", "docker", "agile"
}
WEAK_ACTION_VERBS = {
    "responsible", "assisted", "helped", "worked", "participated", "managed", "handled",
    "supported", "did", "tasked", "involved", "coordinated", "executed", "led"
}
UNPROFESSIONAL_PHRASES = {
    "i am", "i'm", "i have", "really", "very", "just", "cool", "awesome", "kind of",
    "sort of", "a lot", "stuff", "things", "basically", "literally"
}

try:
    nlp = spacy.load("en_core_web_md")
except OSError:
    try:
        nlp = spacy.load("en_core_web_sm")
    except OSError:
        nlp = None
        print("spaCy model not available. Semantic matching will fallback to exact alias matching.")


def get_doc(text):
    if nlp is None or not text:
        return None
    return nlp(text)


def normalize_text(text):
    text = text.lower()
    text = text.replace("&", " and ")
    text = re.sub(r"[^a-z0-9+]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def preprocess_text(text):
    text = normalize_text(text)
    words = text.split()
    processed_words = [word for word in words if word not in STOPWORDS]
    return " ".join(processed_words)


def has_heading(text, patterns):
    for pattern in patterns:
        if re.search(pattern, text, re.I):
            return True
    return False


def detect_contact_info(text):
    email = re.search(r'\b[\w.+-]+@[\w-]+\.[\w.-]+\b', text)
    phone = re.search(r'(\+?\d[\d\-\s]{7,}\d)', text)
    linkedin = re.search(r'\blinkedin\.com\b', text, re.I)
    website = re.search(r'\b(?:https?://)?(?:www\.)?[a-z0-9-]+\.(com|io|org|net|in)\b', text, re.I)
    return bool(email or phone or linkedin or website)


def detect_summary(text):
    return has_heading(text, [
        r'\bprofessional summary\b',
        r'\bsummary\b',
        r'\babout me\b',
        r'\bcareer summary\b'
    ])


def detect_skills_section(text):
    return has_heading(text, [
        r'\btechnical skills\b',
        r'\bskills\b',
        r'\bcore skills\b'
    ])


def detect_education(text):
    return has_heading(text, [
        r'\beducation\b',
        r'\bacademic\b',
        r'\bqualifications\b'
    ]) or bool(re.search(r'\b(bachelor|master|b\.a\.|b\.s\.|m\.s\.|ph\.d|degree|university|college)\b', text, re.I))


def detect_experience(text):
    heading = has_heading(text, [
        r'\bexperience\b',
        r'\bwork history\b',
        r'\bemployment\b',
        r'\bprofessional experience\b'
    ])
    evidence = bool(re.search(r'\b(worked|internship|employed|developed|managed|led|company|team|engineer|analyst|consultant|developer)\b', text, re.I))
    has_years = bool(re.search(r'\b(19|20)\d{2}\b', text))
    return bool(heading or (evidence and has_years) or evidence)


def detect_projects(text):
    mention_count = len(re.findall(r'\bprojects?\b', text, re.I))
    heading = has_heading(text, [
        r'\bprojects?\b',
        r'\brelevant projects\b',
        r'\bproject experience\b'
    ])
    return bool(heading or mention_count > 0)


def detect_certifications(text):
    return has_heading(text, [
        r'\bcertifications?\b',
        r'\bcertificate\b',
        r'\bcertified\b'
    ]) or bool(re.search(r'\b(certification|certified|certificate|credentials?)\b', text, re.I))


def detect_achievements(text):
    return has_heading(text, [
        r'\bachievements?\b',
        r'\bawards?\b',
        r'\baccomplishments?\b'
    ]) or bool(re.search(r'\b(award|achievement|accomplishment|honor|recognized|published|won)\b', text, re.I))


def has_bullets(text):
    return bool(re.search(r'^[\s\-\u2022\*]+\S+', text, re.M))


def calculate_project_score(text):
    mention_count = len(re.findall(r'\bprojects?\b', text, re.I))
    heading = has_heading(text, [r'\bprojects?\b', r'\brelevant projects\b', r'\bproject experience\b'])
    if heading and mention_count >= 2:
        return 100
    if heading or mention_count > 0:
        return 75
    return 0


def calculate_experience_score(text):
    heading = has_heading(text, [
        r'\bexperience\b',
        r'\bwork history\b',
        r'\bemployment\b',
        r'\bprofessional experience\b'
    ])
    company_evidence = bool(re.search(r'\b(company|worked|internship|employed|managed|led|developed|engineer|analyst|consultant|developer)\b', text, re.I))
    has_years = len(re.findall(r'\b(19|20)\d{2}\b', text))
    if heading and has_years >= 1:
        return 100
    if heading or (company_evidence and has_years >= 1):
        return 80
    if company_evidence:
        return 60
    return 0


def calculate_education_score(text):
    heading = has_heading(text, [
        r'\beducation\b',
        r'\bacademic\b',
        r'\bqualifications\b'
    ])
    degree_evidence = bool(re.search(r'\b(bachelor|master|b\.a\.|b\.s\.|m\.s\.|ph\.d|degree|university|college)\b', text, re.I))
    if heading and degree_evidence:
        return 100
    if heading or degree_evidence:
        return 80
    return 0


def calculate_formatting_score(text, section_count, has_contact):
    bullets = has_bullets(text)
    heading_score = 1.0 if section_count >= 4 else 0.6 if section_count >= 2 else 0.3 if section_count == 1 else 0.0
    contact_score = 0.2 if has_contact else 0.0
    bullet_score = 0.25 if bullets else 0.0
    line_score = 0.15 if text.count('\n') >= 5 else 0.0
    score = heading_score * 0.45 + bullet_score * 0.25 + contact_score * 0.2 + line_score * 0.1
    return int(min(1.0, score) * 100)


def count_repeated_words(text, limit=5):
    words = [w for w in normalize_text(text).split() if w not in STOPWORDS]
    freq = {}
    for word in words:
        freq[word] = freq.get(word, 0) + 1
    repeated = {word: count for word, count in freq.items() if count > 2}
    return dict(sorted(repeated.items(), key=lambda item: item[1], reverse=True)[:limit])


def detect_weak_action_verbs(text):
    normalized = normalize_text(text)
    return sum(normalized.count(f" {verb} ") for verb in WEAK_ACTION_VERBS)


def detect_unprofessional_tone(text):
    normalized = normalize_text(text)
    return sum(1 for phrase in UNPROFESSIONAL_PHRASES if phrase in normalized)


def evaluate_readability(text):
    sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
    words = normalize_text(text).split()
    if not sentences or not words:
        return 0
    avg_sentence_length = len(words) / len(sentences)
    avg_word_length = sum(len(w) for w in words) / len(words)
    score = 100 - max(0, (avg_sentence_length - 15) * 2) - max(0, (avg_word_length - 5) * 2)
    return int(max(0, min(100, score)))


def evaluate_bullet_consistency(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    bullets = [line for line in lines if re.match(r'^[\-\*\u2022\•]\s+', line)]
    if not bullets:
        return 0
    ratio = len(bullets) / len(lines)
    return int(min(1.0, ratio) * 100)


def calculate_quality_score(text):
    repeated = count_repeated_words(text)
    repeated_count = len(repeated)
    weak_verbs = detect_weak_action_verbs(text)
    unprofessional = detect_unprofessional_tone(text)
    readability = evaluate_readability(text)
    bullets = evaluate_bullet_consistency(text)

    grammar = max(0, 100 - min(30, repeated_count * 4 + weak_verbs * 2))
    tone = max(0, 100 - min(30, unprofessional * 5))
    score = (
        readability * 0.25 +
        grammar * 0.2 +
        bullets * 0.2 +
        tone * 0.15 +
        max(0, 100 - repeated_count * 8) * 0.1 +
        max(0, 100 - weak_verbs * 6) * 0.1
    )
    return int(max(0, min(100, score)))


def build_quality_insights(text):
    repeated = count_repeated_words(text)
    weak_verbs = detect_weak_action_verbs(text)
    unprofessional = detect_unprofessional_tone(text)
    readability = evaluate_readability(text)
    bullets = evaluate_bullet_consistency(text)

    insights = []
    if repeated:
        insights.append(f"Repeated words detected: {', '.join(repeated.keys())}. Consider more varied phrasing.")
    if weak_verbs:
        insights.append("Your resume uses weak action verbs. Replace them with strong verbs such as 'led', 'designed', or 'optimized'.")
    if unprofessional:
        insights.append("Some phrases diminish professional tone. Remove casual wording like 'really', 'just', or 'sort of'.")
    if readability < 60:
        insights.append("Improve readability by using shorter sentences and clearer structure.")
    if bullets == 0:
        insights.append("Use consistent bullet formatting for achievements and responsibilities.")
    return insights


def format_stars(rating):
    filled = '★' * int(rating)
    empty = '☆' * (5 - int(rating))
    return filled + empty


def estimate_ats_improvement(skill, status, importance):
    base = 6 if importance >= 4 else 4 if importance == 3 else 2
    if status == 'missing':
        value = base + 2
    elif status == 'weak':
        value = max(1, base - 1)
    else:
        value = 0
    return value


def compute_skill_importance(skill):
    if skill in HIGH_PRIORITY_SKILLS:
        return 5
    if len(skill.split()) >= 2:
        return 4
    return 3


def status_label(status):
    return 'Matched' if status == 'matched' else 'Weak' if status == 'weak' else 'Missing'


def create_skill_detail(skill, status, similarity):
    importance = compute_skill_importance(skill)
    return {
        'skill': skill,
        'status': status_label(status),
        'importance': format_stars(importance),
        'estimatedImprovement': f"+{estimate_ats_improvement(skill, status, importance)}%",
        'similarity': int(similarity * 100) if isinstance(similarity, float) else 0,
        'importanceRating': importance
    }


def build_keyword_heatmap(skill_details):
    matched = [item['skill'] for item in skill_details if item['status'] == 'Matched']
    weak = [item['skill'] for item in skill_details if item['status'] == 'Weak']
    missing = [item['skill'] for item in skill_details if item['status'] == 'Missing']
    return {
        'matchedKeywords': matched,
        'weakKeywords': weak,
        'missingKeywords': missing
    }


def has_exact_skill(processed_text, skill):
    aliases = SKILL_ALIASES.get(skill, [skill])
    for alias in aliases:
        alias_text = normalize_text(alias)
        if not alias_text:
            continue
        if alias_text in processed_text:
            return True
    return False


def has_skill(processed_text, skill, resume_doc=None):
    if has_exact_skill(processed_text, skill):
        return True
    if resume_doc is not None:
        similarity = semantic_skill_match(skill, resume_doc)
        return similarity >= SIMILARITY_MATCH_THRESHOLD
    return False


def semantic_skill_match(skill, resume_doc):
    if resume_doc is None or nlp is None:
        return 0.0
    skill_doc = nlp(skill)
    if not skill_doc.vector_norm:
        return 0.0

    best_similarity = 0.0
    try:
        overall = skill_doc.similarity(resume_doc)
        best_similarity = max(best_similarity, overall)
    except Exception:
        pass

    for span in list(resume_doc.noun_chunks) + list(resume_doc.ents):
        if span.vector_norm:
            try:
                best_similarity = max(best_similarity, skill_doc.similarity(span))
            except Exception:
                continue

    for token in resume_doc:
        if token.has_vector and not token.is_stop:
            try:
                best_similarity = max(best_similarity, skill_doc.similarity(token))
            except Exception:
                continue

    return best_similarity


def get_skill_state(skill, processed_text, resume_doc):
    if has_exact_skill(processed_text, skill):
        return "matched", 1.0

    similarity = semantic_skill_match(skill, resume_doc)
    if similarity >= SIMILARITY_MATCH_THRESHOLD:
        return "matched", similarity
    if similarity >= SIMILARITY_WEAK_THRESHOLD:
        return "weak", similarity
    return "missing", similarity


def extract_skills_from_description(job_description, fallback_skills=None):
    if not job_description:
        return fallback_skills or []

    processed_description = preprocess_text(job_description)
    description_doc = get_doc(job_description)
    detected_skills = []

    for skill, aliases in SKILL_ALIASES.items():
        if has_exact_skill(processed_description, skill):
            detected_skills.append(skill)
            continue

        if description_doc is not None:
            similarity = semantic_skill_match(skill, description_doc)
            if similarity >= SIMILARITY_MATCH_THRESHOLD:
                detected_skills.append(skill)

    if detected_skills:
        return detected_skills

    return fallback_skills or []


def analyze_resume_text(text, job_role, required_skills=None, job_description=None):
    if not text or not job_role:
        return {"error": "Missing text or jobRole"}

    if required_skills:
        if isinstance(required_skills, str):
            required_skills = [skill.strip() for skill in required_skills.split(',') if skill.strip()]
        elif isinstance(required_skills, list):
            required_skills = [str(skill).strip() for skill in required_skills if str(skill).strip()]
        else:
            required_skills = []
    else:
        required_skills = extract_skills_from_description(job_description)

    if not required_skills:
        if job_role in DATASETS:
            required_skills = DATASETS[job_role]
        else:
            required_skills = []

    processed_text = preprocess_text(text)
    resume_doc = get_doc(text)

    matched_skills = []
    weak_skills = []
    missing_skills = []
    skill_details = []

    for skill in required_skills:
        status, similarity = get_skill_state(skill, processed_text, resume_doc)
        detail = create_skill_detail(skill, status, similarity)
        skill_details.append(detail)

        if status == 'matched':
            matched_skills.append(skill)
        elif status == 'weak':
            weak_skills.append(skill)
        else:
            missing_skills.append(skill)

    total_skills = len(required_skills)
    skill_score = 0
    if total_skills > 0:
        weighted_score = sum(1.0 if detail['status'] == 'Matched' else 0.6 if detail['status'] == 'Weak' else 0.0 for detail in skill_details)
        skill_score = int((weighted_score / total_skills) * 100)

    contact_present = detect_contact_info(text)
    summary_present = detect_summary(text)
    skills_section_present = detect_skills_section(text)
    skills_present = skills_section_present or any(has_skill(processed_text, skill, resume_doc) for skill in SKILL_ALIASES)
    education_present = detect_education(text)
    experience_present = detect_experience(text)
    projects_present = detect_projects(text)
    certifications_present = detect_certifications(text)
    achievements_present = detect_achievements(text)

    section_status = [
        {
            "name": "Contact Information",
            "present": contact_present,
            "impact": "Contact details help ATS parse your resume and make it easy for recruiters to reach you."
        },
        {
            "name": "Professional Summary",
            "present": summary_present,
            "impact": "A summary helps ATS and recruiters understand your career focus and core strengths quickly."
        },
        {
            "name": "Skills",
            "present": skills_present,
            "impact": "Clear skills sections improve keyword matching and help the ATS identify your technical strengths."
        },
        {
            "name": "Education",
            "present": education_present,
            "impact": "Education details improve your resume's credibility and support role alignment."
        },
        {
            "name": "Experience",
            "present": experience_present,
            "impact": "Experience sections help ATS validate your work history and job relevance."
        },
        {
            "name": "Projects",
            "present": projects_present,
            "impact": "Project details show practical application of your skills and strengthen ATS relevance."
        },
        {
            "name": "Certifications",
            "present": certifications_present,
            "impact": "Certifications can give your resume an extra ATS ranking boost for specialized roles."
        },
        {
            "name": "Achievements",
            "present": achievements_present,
            "impact": "Achievements and awards help your resume stand out and improve ATS impact."
        }
    ]

    resume_sections_score = int((sum(item["present"] for item in section_status) / len(section_status)) * 100)
    projects_score = calculate_project_score(text)
    experience_score = calculate_experience_score(text)
    education_score = calculate_education_score(text)
    formatting_score = calculate_formatting_score(text, sum(
        1 for section in section_status if section["present"] and section["name"] in [
            "Contact Information",
            "Professional Summary",
            "Skills",
            "Education",
            "Experience",
            "Projects"
        ]
    ), contact_present)

    score = int(
        skill_score * 0.40 +
        resume_sections_score * 0.15 +
        projects_score * 0.15 +
        experience_score * 0.15 +
        formatting_score * 0.10 +
        education_score * 0.05
    )

    suggestions = []
    if skill_score < 50:
        suggestions.append(f"Your resume lacks many core keywords for a {job_role}. Consider learning and prominently listing the missing skills.")
        if missing_skills:
            suggestions.append(f"Focus primarily on foundational skills like: {', '.join(missing_skills[:4])}.")
    elif skill_score < 80:
        suggestions.append(f"Good start! Your resume matches several key requirements for a {job_role}.")
        suggestions.append(f"To improve your ATS score, consider adding experience with: {', '.join(missing_skills[:3])}.")
    else:
        suggestions.append(f"Great resume! Your skills closely match the {job_role} role.")
        if missing_skills:
            suggestions.append(f"To reach 100%, you could potentially add: {', '.join(missing_skills)}.")

    missing_sections = [item["name"] for item in section_status if not item["present"] and item["name"] in [
        "Contact Information",
        "Professional Summary",
        "Skills",
        "Education",
        "Experience",
        "Projects"
    ]]
    if missing_sections:
        suggestions.append(f"Consider adding or strengthening: {', '.join(missing_sections)}.")

    if not certifications_present or not achievements_present:
        suggestions.append("Consider including certifications or achievements to strengthen ATS and recruiter impact.")

    suggestions.append("Ensure that the keywords are used naturally in context of your experience, rather than just listed.")

    quality_score = calculate_quality_score(text)
    quality_insights = build_quality_insights(text)
    keyword_heatmap = build_keyword_heatmap(skill_details)

    return {
        "score": score,
        "skillScore": skill_score,
        "qualityScore": quality_score,
        "qualityInsights": quality_insights,
        "projectsScore": projects_score,
        "experienceScore": experience_score,
        "resumeSectionsScore": resume_sections_score,
        "formattingScore": formatting_score,
        "educationScore": education_score,
        "matchedSkills": matched_skills,
        "weakSkills": weak_skills,
        "missingSkills": missing_skills,
        "skillDetails": skill_details,
        "keywordHeatmap": keyword_heatmap,
        "suggestions": suggestions,
        "sectionSummary": section_status
    }


@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json or {}
    text = data.get('text', '')
    job_role = data.get('jobRole', '')
    job_description = data.get('jobDescription', '')
    required_skills = data.get('requiredSkills')

    result = analyze_resume_text(text, job_role, required_skills, job_description)
    if "error" in result:
        return jsonify(result), 400

    return jsonify(result)


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=8000, debug=True)
