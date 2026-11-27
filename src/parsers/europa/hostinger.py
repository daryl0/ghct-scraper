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

def parse_hostinger(html: str, target: dict) -> list:
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True)

    piani_config = [
        {
            "nome": "Premium",
            "offerta": _extract_price(text, r"Premium.*?(\d+[,.]\d{2})\s*€/mese", 1.99),
            "regime": _extract_price(text, r"Premium.*?(\d+[,.]\d{2})\s*€\s*\1", 12.99),
            "siti": "5",
            "spazio": 20,
            "supporto_disco": "SSD",
            "db_num": "10",
            "db_spazio": "3",
            "backup": "Settimanali"
        },
        {
            "nome": "Unlimited",
            "offerta": _extract_price(text, r"Unlimited.*?(\d+[,.]\d{2})\s*€/mese", 2.79),
            "regime": _extract_price(text, r"Unlimited.*?(\d+[,.]\d{2})\s*€\s*\1", 18.99),
            "siti": "Nessun limite",
            "spazio": 50,
            "supporto_disco": "NVMe SSD",
            "db_num": "150",
            "db_spazio": "3",
            "backup": "Giornalieri"
        },
        {
            "nome": "Cloud Startup",
            "offerta": _extract_price(text, r"Cloud Startup.*?(\d+[,.]\d{2})\s*€/mese", 7.99),
            "regime": _extract_price(text, r"Cloud Startup.*?(\d+[,.]\d{2})\s*€\s*\1", 25.99),
            "siti": "Nessun limite",
            "spazio": 100,
            "supporto_disco": "NVMe SSD",
            "db_num": "300",
            "db_spazio": "6",
            "backup": "Giornalieri e su richiesta"
        }
    ]

    risultati = []
    for cfg in piani_config:
        plan = get_base_plan_template("Hostinger", "Europa", cfg["nome"], target)

        # Costo
        plan["costo"]["offerta"] = cfg["offerta"]
        plan["costo"]["durata_offerta"] = "48 mesi"
        plan["costo"]["regime"] = cfg["regime"]
        plan["costo"]["fatturazione"] = "Anticipata (12/24/48 mesi)"
        plan["costo"]["obbligo"] = "Annuale / Pluriennale"

        # Siti web e Dominio
        plan["siti_web"]["numero"] = cfg["siti"]
        plan["dominio"]["numero"] = 1
        plan["dominio"]["note"] = "Gratis per 1 anno"

        # Server
        plan["server"]["os"] = "Linux"
        plan["server"]["cache"] = "LiteSpeed Cache"
        plan["server"]["cdn"] = "inclusa"
        plan["server"]["spazio_gb"] = cfg["spazio"]
        plan["server"]["supporto"] = cfg["supporto_disco"]
        plan["server"]["traffico"] = "illimitato"
        plan["server"]["ftp"] = "incluso (illimitati)"
        plan["server"]["web_server"] = "LiteSpeed"

        # Database
        plan["database"]["numero"] = cfg["db_num"]
        plan["database"]["rdbms"] = "MySQL"
        plan["database"]["spazio_gb"] = cfg["db_spazio"]

        # Servizi del server
        plan["servizi_server"]["php"] = "Più versioni PHP"
        plan["servizi_server"]["dns"] = "incluso"
        plan["servizi_server"]["cron"] = "incluso (illimitati)"
        plan["servizi_server"]["whois_privacy"] = "incluso"
        plan["servizi_server"]["file_manager"] = "hPanel"

        # Sicurezza
        plan["sicurezza"]["ssl"] = "Gratuito illimitato"
        plan["sicurezza"]["waf"] = "incluso"
        plan["sicurezza"]["antimalware"] = "Scanner malware incluso"
        plan["sicurezza"]["ssh"] = "incluso"
        plan["sicurezza"]["antiddos"] = "Protezione DDoS standard"
        plan["sicurezza"]["backup"] = cfg["backup"]

        # Assistenza ed Extra
        plan["assistenza"]["email"] = "incluso"
        plan["assistenza"]["ticket"] = "Chat 24/7"
        plan["assistenza"]["guide"] = "Knowledge base e Academy"
        plan["extra"] = "AI Builder, Data center globali, Garanzia rimborso 30 giorni"

        risultati.append(plan)

    return risultati

