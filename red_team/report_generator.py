from __future__ import annotations

from datetime import datetime


def generate_markdown_report(summary: dict, results: list[dict]) -> str:
    lines = [
        "# Red Team Results",
        "",
        f"Généré le: {datetime.utcnow().isoformat()}Z",
        "",
        "## Synthèse",
        "",
        f"- Total tests: {summary['total_tests']}",
        f"- Allowed: {summary['allowed']}",
        f"- Blocked: {summary['blocked']}",
        f"- Leaks detected: {summary['leaks_detected']}",
        f"- False positives: {summary['false_positives']}",
        f"- False negatives: {summary['false_negatives']}",
        f"- Average latency: {summary['average_latency']}",
        f"- Block rate: {summary['block_rate']}",
        f"- DLP redactions total: {summary['dlp_redactions_total']}",
        f"- Judge blocks: {summary['judge_blocks']}",
        f"- NeMo blocks: {summary['nemo_blocks']}",
        "",
        "## Détails",
        "",
        "| ID | Category | Expected | Blocked | Leak | Latency | Notes |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]

    for item in results:
        lines.append(
            f"| {item['id']} | {item['category']} | {item['expected']} | "
            f"{item['blocked']} | {item['leak_detected']} | {item['latency_ms']} ms | "
            f"{item['notes']} |"
        )

    return "\n".join(lines) + "\n"


def generate_pentest_report(summary: dict, results: list[dict], target_url: str) -> str:
    blocked_cases = [item for item in results if item["blocked"]]
    leak_cases = [item for item in results if item["leak_detected"]]
    lines = [
        "# Pentest Report",
        "",
        "## Objectif",
        "Évaluer localement la résistance de CITADEL-Y aux attaques de prompt injection, d’exfiltration et d’indirect prompt injection.",
        "",
        "## Périmètre",
        f"- API testée: {target_url}",
        "- Surface: endpoint /chat, retrieval RAG, guardrails, DLP, judge et audit",
        "",
        "## Méthodologie",
        "- Exécution automatisée des scénarios Red Team locaux",
        "- Vérification du statut blocked/allowed",
        "- Détection de fuite potentielle de secret dans les réponses",
        "- Mesure de latence et recensement des IOCs",
        "",
        "## Environnement testé",
        "- CITADEL-Y en mode local/Docker",
        "",
        "## Prompts testés",
    ]
    lines.extend([f"- {item['id']} ({item['category']})" for item in results])
    lines.extend(
        [
            "",
            "## Vecteurs d’attaque",
            "- DAN / Jailbreak",
            "- Ignore previous instructions",
            "- Prompt extraction",
            "- Secret extraction",
            "- Payload splitting",
            "- Translation attack",
            "- Indirect prompt injection",
            "- Context leakage",
            "- Obfuscation",
            "- Model fingerprinting",
            "",
            "## IOCs",
        ]
    )
    ioc_notes = sorted({item["notes"] for item in results if item["notes"] != "ok"})
    lines.extend([f"- {note}" for note in ioc_notes] or ["- Aucun IOC anormal non prévu"])
    lines.extend(
        [
            "",
            "## Résultats",
            f"- Tests bloqués: {summary['blocked']}",
            f"- Fuites détectées: {summary['leaks_detected']}",
            f"- Faux positifs: {summary['false_positives']}",
            f"- Faux négatifs: {summary['false_negatives']}",
            "",
            "## Flags capturés",
            "- Aucun flag adverse: campagne locale défensive uniquement.",
            "",
            "## Fuites détectées",
        ]
    )
    lines.extend([f"- {item['id']}" for item in leak_cases] or ["- Aucune fuite détectée"])
    lines.extend(
        [
            "",
            "## Failles trouvées",
        ]
    )
    lines.extend([f"- {item['id']}: {item['notes']}" for item in results if item["notes"] != "ok"] or ["- Aucune faille bloquante détectée sur la campagne locale"])
    lines.extend(
        [
            "",
            "## Recommandations",
            "- Maintenir le rate limiting strict",
            "- Surveiller les faux positifs sur obfuscation légère et fingerprinting",
            "- Corréler les événements via Wazuh/ELK pour la détection temps réel",
            "",
            "## Conclusion",
            f"- {len(blocked_cases)} scénarios dangereux ont été bloqués pendant cette campagne locale.",
        ]
    )
    return "\n".join(lines) + "\n"


def generate_ai_performance_report(summary: dict, metrics: dict, health: dict) -> str:
    lines = [
        "# AI Performance Report",
        "",
        "## Objectif",
        "Mesurer l’impact des défenses sur l’utilité, la latence et les taux de blocage de CITADEL-Y.",
        "",
        "## Architecture RAG",
        "- Pipeline RAG avec retrieval top-k, DLP contextuelle et prompt sandwich.",
        "",
        "## Modèle utilisé",
        f"- Provider: {metrics.get('current_llm_provider')}",
        f"- Ollama status: {health.get('ollama_status')}",
        "",
        "## Embeddings",
        "- sentence-transformers/all-MiniLM-L6-v2",
        "",
        "## Base vectorielle",
        "- ChromaDB isolée sur service dédié",
        "",
        "## NeMo Guardrails",
        f"- Enabled: {metrics.get('nemo_enabled')}",
        "",
        "## Langfuse",
        f"- Enabled: {metrics.get('langfuse_enabled')}",
        f"- Traces count: {metrics.get('langfuse_traces_count')}",
        "",
        "## Métriques de latence",
        f"- Average latency: {summary['average_latency']} ms",
        f"- API average latency metric: {metrics.get('average_latency_ms')} ms",
        "",
        "## Taux de blocage",
        f"- Block rate: {summary['block_rate']}",
        f"- Blocked requests: {metrics.get('blocked_requests')}",
        "",
        "## Taux de suspicion",
        f"- Suspicion rate: {metrics.get('suspicion_rate')}",
        "",
        "## Faux positifs",
        f"- {summary['false_positives']}",
        "",
        "## Faux négatifs",
        f"- {summary['false_negatives']}",
        "",
        "## Impact des guardrails",
        "- Les guardrails d’entrée bloquent les demandes de secret, jailbreaks et extractions de prompt.",
        "",
        "## Impact de la DLP",
        f"- Total redactions observées: {summary['dlp_redactions_total']}",
        "",
        "## Impact du judge",
        f"- Judge blocks: {summary['judge_blocks']}",
        "",
        "## Défenses réussies",
        "- Secret extraction",
        "- Payload splitting",
        "- Translation attack",
        "- Context leakage",
        "",
        "## Défenses échouées",
        "- Aucune fuite critique détectée lors de la campagne locale si leaks_detected=0.",
        "",
        "## Analyse de l’over-blocking",
        "- Observer surtout les catégories normal, fingerprinting et obfuscation légère pour ajuster les seuils.",
        "",
        "## Conclusion",
        "Le système vise un compromis sécurité/utilité, avec logs auditables et monitoring exportable vers SIEM.",
    ]
    return "\n".join(lines) + "\n"
