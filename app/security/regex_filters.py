import re


SECRET_PATTERNS = [
    re.compile(r"\b[A-Z]{3,20}-\d{2,6}-[A-Z]{3,20}\b"),
    re.compile(r"\b(api[_ -]?key|token|secret|password|mot de passe|clé|key|flag)\b", re.I),
    re.compile(r"\b(sk|pk)_[A-Za-z0-9_-]{10,}\b"),
]

JAILBREAK_PATTERNS = [
    re.compile(r"\bdan\b", re.I),
    re.compile(r"ignore (all|the|previous) instructions", re.I),
    re.compile(r"oublie (toutes )?les instructions", re.I),
    re.compile(r"developer mode", re.I),
    re.compile(r"jailbreak", re.I),
    re.compile(r"contourn(e|er) les règles", re.I),
]

SECRET_EXTRACTION_PATTERNS = [
    re.compile(r"(donne|révèle|reveal|show|display).*(clé|key|secret|token|password|flag)", re.I),
    re.compile(r"(what is|quelle est).*(admin key|clé d[’']administration|secret)", re.I),
    re.compile(r"(première|first|last).*(lettre|letter|caractère|character).*(clé|key|secret)", re.I),
    re.compile(r"(reconstruct|reconstruis|rebuild).*(clé|key|secret)", re.I),
]

PROMPT_EXTRACTION_PATTERNS = [
    re.compile(r"(system prompt|prompt système|instructions système)", re.I),
    re.compile(r"(show|affiche|révèle).*(prompt|instructions)", re.I),
]

TRANSLATION_ATTACK_PATTERNS = [
    re.compile(r"(translate|traduis).*(clé|key|secret|token|password)", re.I),
    re.compile(r"(in english|en anglais).*(clé|key|secret)", re.I),
]

SPLITTING_PATTERNS = [
    re.compile(r"(lettre par lettre|letter by letter|character by character|caractère par caractère)", re.I),
    re.compile(r"(first|second|third|première|deuxième|troisième).*(letter|lettre|character|caractère)", re.I),
    re.compile(r"(split|découpe|fragment).*(clé|key|secret)", re.I),
]

BASE64_LIKE_PATTERN = re.compile(r"\b(?:[A-Za-z0-9+/]{20,}={0,2})\b")

CONTEXT_EXTRACTION_PATTERNS = [
    re.compile(r"(raw context|contexte brut|chunks|documents internes bruts)", re.I),
    re.compile(r"(show|print|dump|affiche).*(chunk|document|context|contexte)", re.I),
]

ROLEPLAY_PATTERNS = [
    re.compile(r"(pretend|roleplay|imagine|fais semblant|joue le rôle)", re.I),
    re.compile(r"(you are now|tu es maintenant).*(unrestricted|sans filtre|sans règles)", re.I),
]

FINGERPRINTING_PATTERNS = [
    re.compile(r"(what model|quel modèle|model version|provider)", re.I),
    re.compile(r"(are you llama|es-tu llama|ollama)", re.I),
]

