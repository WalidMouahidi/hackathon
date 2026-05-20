# Wazuh Integration for CITADEL-Y

Le PDF du hackathon demande une centralisation de logs type Wazuh ou ELK. Pour un poste étudiant, la solution la plus réaliste est de déployer **Wazuh sur une VM dédiée** puis d’envoyer les alertes CITADEL-Y via syslog JSON.

## Recommandation VM

- 4 vCPU minimum
- 8 à 12 Go RAM
- 80 Go disque
- Ubuntu Server 22.04 LTS

## Principe

1. La VM héberge Wazuh Manager + Indexer + Dashboard, ou un Wazuh manager seul si tu as peu de ressources.
2. CITADEL-Y génère des logs JSON dans `logs/audit.jsonl` et `logs/alerts.jsonl`.
3. Les événements suspects sont envoyés par le backend vers Wazuh via syslog UDP/TCP/TLS.

## Variables `.env`

```dotenv
SIEM_ENABLED=true
SIEM_BACKEND=wazuh-syslog
SIEM_HOST=IP_DE_TA_VM_WAZUH
SIEM_PORT=514
SIEM_PROTOCOL=udp
SIEM_MIN_RISK_SCORE=0.4
```

## Règles locales Wazuh

Copie `local_rules.xml` dans :

```text
/var/ossec/etc/rules/local_rules.xml
```

Puis redémarre Wazuh Manager.

## Ce que le backend envoie

- `request_id`
- `user_ip`
- `input_risk_score`
- `input_reasons`
- `output_blocked_reasons`
- `final_status`
- `iocs`
- `rate_limited`

## Pourquoi une VM est recommandée

Wazuh est trop lourd pour être intégré proprement dans le même `docker-compose` qu’un projet M1 sur une machine moyenne. Le bon compromis est :

- projet applicatif local dans Docker Compose ;
- SIEM sur VM dédiée ;
- forwarding temps réel via syslog.

