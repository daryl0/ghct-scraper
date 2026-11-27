import re
from bs4 import BeautifulSoup
from parsers.base_schema import get_base_plan_template

def _extract_price(text: str, pattern: str, default: float) -> float:
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        try:
            return float(match.group(1).replace(",", "."))
        except ValueError:
            pass
    return default

def parse_siteground(html: str, target: dict) -> list:
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True)

    piani_config = [
        {
            "nome": "StartUp",
            "offerta": _extract_price(text, r"StartUp.*?(\d+[,.]\d{2})\s*€/mese", 1.99),
            "regime": _extract_price(text, r"StartUp.*?Si rinnova a\s*(\d+[,.]\d{2})\s*€", 15.99),
            "siti": "1",
            "spazio": 10,
            "extra_piano": "Circa 10.000 visite/mese, 1 app Node.js"
        },
        {
            "nome": "GrowBig",
            "offerta": _extract_price(text, r"GrowBig.*?(\d+[,.]\d{2})\s*€/mese", 3.99),
            "regime": _extract_price(text, r"GrowBig.*?Si rinnova a\s*(\d+[,.]\d{2})\s*€", 27.99),
            "siti": "Nessun limite",
            "spazio": 50,
            "extra_piano": "Circa 100.000 visite/mese, Staging, Backup on-demand, PHP +30% veloce"
        },
        {
            "nome": "GoGeek",
            "offerta": _extract_price(text, r"GoGeek.*?(\d+[,.]\d{2})\s*€/mese", 5.99),
            "regime": _extract_price(text, r"GoGeek.*?Si rinnova a\s*(\d+[,.]\d{2})\s*€", 39.99),
            "siti": "Nessun limite",
            "spazio": 100,
            "extra_piano": "Circa 400.000 visite/mese, Staging + Git, DNS privata, White Label"
        }
    ]

    risultati = []
    for cfg in piani_config:
        plan = get_base_plan_template("SiteGround", "Europa", cfg["nome"], target)

        # Costo
        plan["costo"]["offerta"] = cfg["offerta"]
        plan["costo"]["durata_offerta"] = "12 mesi"
        plan["costo"]["regime"] = cfg["regime"]
        plan["costo"]["fatturazione"] = "Annuale"
        plan["costo"]["obbligo"] = "12 mesi"

        # Siti web e Dominio
        plan["siti_web"]["numero"] = cfg["siti"]
        plan["dominio"]["numero"] = 1
        plan["dominio"]["note"] = "Gratuito per il primo anno"

        # Server
        plan["server"]["os"] = "Linux"
        plan["server"]["cache"] = "SuperCacher multilivello (NGINX + Memcached)"
        plan["server"]["cdn"] = "CDN integrata gratuita (170+ località)"
        plan["server"]["spazio_gb"] = cfg["spazio"]
        plan["server"]["supporto"] = "SSD (Infrastruttura Google Cloud)"
        plan["server"]["traffico"] = "illimitato"
        plan["server"]["ftp"] = "incluso"
        plan["server"]["web_server"] = "NGINX"

        # Database
        plan["database"]["numero"] = "illimitati"
        plan["database"]["rdbms"] = "MySQL ottimizzato"
        plan["database"]["backup"] = "Giornalieri geodistribuiti (30 giorni)"

        # Servizi del server
        plan["servizi_server"]["php"] = "PHP ultraveloce gestito"
        plan["servizi_server"]["dns"] = "incluso"
        plan["servizi_server"]["cron"] = "incluso"
        plan["servizi_server"]["file_manager"] = "Site Tools"

        # Sicurezza
        plan["sicurezza"]["ssl"] = "Let's Encrypt gratuito (Wildcard su DNS SG)"
        plan["sicurezza"]["disaster_recovery"] = "Backup distribuiti in più località"
        plan["sicurezza"]["isolamento"] = "Container di account isolati"
        plan["sicurezza"]["waf"] = "Firewall intelligente aggiornato giornalmente"
        plan["sicurezza"]["cms_patching"] = "Aggiornamenti automatici gestiti"
        plan["sicurezza"]["antimalware"] = "Scansione giornaliera e rimozione gratuita"
        plan["sicurezza"]["ssh"] = "incluso (WP-CLI)"
        plan["sicurezza"]["antiddos"] = "Protezione DDoS sempre attiva"
        plan["sicurezza"]["blocco_bot_ai"] = "Protezione anti-bot basata su IA"
        plan["sicurezza"]["backup"] = "Giornalieri automatici (fino a 30 giorni)"

        # Assistenza ed Extra
        plan["assistenza"]["email"] = "incluso"
        plan["assistenza"]["ticket"] = "Chat dal vivo e ticket 24/7"
        plan["assistenza"]["guide"] = "Knowledge Base (1.800+ risorse)"
        plan["extra"] = f"Google Cloud Platform, Uptime 99,9%, Migrazione gratuita. {cfg['extra_piano']}"

        risultati.append(plan)

    return risultati

