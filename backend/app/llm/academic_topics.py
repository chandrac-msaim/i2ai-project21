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
