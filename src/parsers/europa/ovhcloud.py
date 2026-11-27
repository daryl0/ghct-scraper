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

def parse_ovhcloud(html: str, target: dict) -> list:
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True)

    # Configurazione dei piani OVHcloud (Starter, Personale, Pro, Performance)
    piani_config = [
        {"nome": "Starter", "offerta": _extract_price(text, r"Starter.*?(\d+[,.]\d{2})\s*€", 1.59), "regime": 2.59, "siti": "1", "spazio": 1, "db_num": "1", "db_spazio": "250 MB", "ssh": "non incluso", "cdn": "non incluso"},
        {"nome": "Personale", "offerta": _extract_price(text, r"Personale.*?(\d+[,.]\d{2})\s*€", 2.99), "regime": 5.99, "siti": "15", "spazio": 100, "db_num": "5", "db_spazio": "1 GB ciascuno", "ssh": "non incluso", "cdn": "non incluso"},
        {"nome": "Pro", "offerta": _extract_price(text, r"Pro.*?(\d+[,.]\d{2})\s*€", 1.99), "regime": 9.99, "siti": "100", "spazio": 250, "db_num": "10", "db_spazio": "2 GB ciascuno", "ssh": "incluso", "cdn": "opzionale"},
        {"nome": "Performance", "offerta": _extract_price(text, r"Performance.*?(\d+[,.]\d{2})\s*€", 6.99), "regime": 19.99, "siti": "150", "spazio": 500, "db_num": "20", "db_spazio": "2 GB ciascuno", "ssh": "incluso", "cdn": "CDN Basic inclusa"}
    ]

    risultati = []
    for cfg in piani_config:
        plan = get_base_plan_template("OVHcloud", "Europa", cfg["nome"], target)
        plan["costo"] = {"offerta": cfg["offerta"], "durata_offerta": "12 mesi", "regime": cfg["regime"], "fatturazione": "Annuale / Pluriennale", "obbligo": "Annuale"}
        plan["siti_web"]["numero"] = cfg["siti"]
        plan["dominio"] = {"numero": 1, "note": "Gratis il primo anno"}
        plan["server"] = {"os": "Linux", "cdn": cfg["cdn"], "spazio_gb": cfg["spazio"], "supporto": "SSD", "traffico": "illimitato", "ftp": "incluso (multi-FTP su Pro/Performance)"}
        plan["database"] = {"numero": cfg["db_num"], "rdbms": "MySQL", "spazio_gb": cfg["db_spazio"]}
        plan["servizi_server"] = {"dns": "incluso", "cron": "incluso", "file_manager": "Spazio Cliente OVHcloud"}
        plan["sicurezza"] = {"ssl": "Certificati SSL illimitati", "antimalware": "Antivirus e antispam email", "ssh": cfg["ssh"], "antiddos": "Protezione anti-DDoS (L7)", "backup": "Automatici fino a 30 giorni"}
        plan["assistenza"] = {"telefono": "Lun-Ven 08:00-18:00 (+39 02 5560 0423)", "email": "incluso", "ticket": "Chat e ticket", "guide": "presenti online"}
        plan["extra"] = "Cloud europeo sovrano, Disponibilità osservata 99,9%"
        risultati.append(plan)

    return risultati

