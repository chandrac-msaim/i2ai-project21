"""Reviewed topic/keyword vocabulary shared by extraction and output validation."""
INTEREST_KEYWORDS: dict[str, list[str]] = {
    # ai_governance_finance
    "AI governance": ["governance", "regulat", "compliance", "responsible ai"],
    "Financial services": ["bank", "financ", "credit", "fintech", "insurance"],
    "Model risk": ["model risk", "model validation", "credit risk", "risk model"],
    # healthcare_analytics
    "Healthcare analytics": ["health", "hospital", "clinical", "patient", "medic"],
    "Data science": ["data scien", "statistic", "dashboard", "a/b test", "analytics"],
    "Public health": ["public health", "epidemiolog", "readmission"],
    # cybersecurity
    "Cybersecurity": ["secur", "cyber", "incident response", "siem", "vulnerab", "threat"],
    "AI security": ["attacks on ml", "adversarial", "securing ai"],
    "Privacy": ["privacy", "gdpr"],
    # product_data_science
    "Product management": ["product manag", "product metric", "roadmap", "products"],
    "Experimentation": ["a/b test", "experiment"],
    # public_policy
    "Public policy": ["policy", "public service", "civic"],
    "Government technology": ["government", "digital service"],
    "AI ethics": ["ethic", "fairness", "bias", "responsible"],
    # ai_agents_engineering
    "AI agents": ["agent", "chatbot", "assistant"],
    "Software engineering": ["software", "backend", "api", "python"],
    "LLM applications": ["llm", "language model", "chatbot", "gpt", "nlp"],
    # strategy_consulting
    "Strategy": ["strateg"],
    "Consulting": ["consult"],
    "Change management": ["transformation", "change manag", "workshop", "process redesign"],
    # mlops_data_engineering
    "MLOps": ["mlops", "deploying models", "model deployment", "devops"],
    "Data engineering": ["pipeline", "data engineer", "etl", "streaming", "database"],
    "Cloud": ["cloud", "aws", "azure", "gcp"],
    # soft skills
    "Leadership": ["leadership", "led a team", "mentor"],
    "Communication": ["public speaking", "communication skills", "presentation"],
    # undergraduate majors
    "Machine learning": ["machine learning", "deep learning"],
    "Computer science": ["computer science"],
    "Economics": ["economics"],
    "Statistics": ["statistics major", "degree in statistics"],
    "Backend APIs": ["backend", "api"],
    "Python development": ["python"],
    "Cloud computing": ["cloud"],
    "Cloud security": ["cloud security"],
    "Robotics": ["robot"],
    "Computer vision": ["vision", "perception"],
    "Edge computing": ["edge comput"],
}

# ---------- interest categories (client feedback 11 Nov: technical and soft skills, career goals) ----------
# technical = tools and methods; soft_skill = how you work with people; domain = industry or subject area;
# career = the student's career goal (one per student, saved by the career-goal field, never guessed from text).
INTEREST_CATEGORIES = ("technical", "soft_skill", "domain", "career")
CATEGORY_LABELS = {"technical": "Technical skills", "soft_skill": "Soft skills", "domain": "Industry and domain",
                   "career": "Career goal"}

_SOFT = {"Leadership", "Communication", "Strategy", "Consulting", "Change management", "Product management"}
_DOMAIN = {"AI governance", "Financial services", "Healthcare analytics", "Public health", "Public policy",
           "Government technology", "AI ethics", "Economics", "Privacy"}
_SOFT_WORDS = ("leadership", "communicat", "teamwork", "negotiat", "presentation", "mentoring", "collaborat",
               "stakeholder", "management", "consult", "strateg")
_DOMAIN_WORDS = ("health", "financ", "bank", "polic", "government", "education", "retail", "energy", "law", "ethic")


def interest_category(label: str) -> str:
    """technical | soft_skill | domain for any interest label (reviewed topics first, then a few word hints).
    Never 'career': that one is set only by the career-goal field."""
    for topic in INTEREST_KEYWORDS:
        if topic.casefold() == label.casefold():
            return "soft_skill" if topic in _SOFT else "domain" if topic in _DOMAIN else "technical"
    low = label.casefold()
    if any(w in low for w in _SOFT_WORDS):
        return "soft_skill"
    if any(w in low for w in _DOMAIN_WORDS):
        return "domain"
    return "technical"
