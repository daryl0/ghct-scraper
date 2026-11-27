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

def parse_cloud86(html: str, target: dict) -> list:
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True)

    # Estrazione dinamica prezzi (periodo 3 anni / promo iniziale e listino standard)
    piani_config = [
        {
            "nome": "Start",
            "offerta": _extract_price(text, r"Start.*?(\d+[,.]\d{2})\s*€/mese", 1.95),
            "regime": _extract_price(text, r"Start.*?prezzo di listino:\s*(\d+[,.]\d{2})", 3.95),
            "siti": "2",
            "spazio": 5,
            "db_num": "5",
            "traffico": "250 GB",
            "supporto_livello": "Supporto base"
        },
        {
            "nome": "Medium",
            "offerta": _extract_price(text, r"Medium.*?(\d+[,.]\d{2})\s*€/mese", 2.95),
            "regime": _extract_price(text, r"Medium.*?prezzo di listino:\s*(\d+[,.]\d{2})", 7.95),
            "siti": "5",
            "spazio": 50,
            "db_num": "10",
            "traffico": "illimitato",
            "supporto_livello": "Supporto avanzato"
        },
        {
            "nome": "Power",
            "offerta": _extract_price(text, r"Power.*?(\d+[,.]\d{2})\s*€/mese", 5.95),
            "regime": _extract_price(text, r"Power.*?prezzo di listino:\s*(\d+[,.]\d{2})", 15.95),
            "siti": "10",
            "spazio": 100,
            "db_num": "20",
            "traffico": "illimitato",
            "supporto_livello": "Supporto avanzato"
        }
    ]

    risultati = []
    for cfg in piani_config:
        plan = get_base_plan_template("Cloud86", "Europa", cfg["nome"], target)

        # Costo
        plan["costo"]["offerta"] = cfg["offerta"]
        plan["costo"]["durata_offerta"] = "36 mesi (12 mesi a tariffa superiore)"
        plan["costo"]["regime"] = cfg["regime"]
        plan["costo"]["fatturazione"] = "Annuale / Triennale"
        plan["costo"]["obbligo"] = "12 o 36 mesi"

        # Siti web e Dominio
        plan["siti_web"]["numero"] = cfg["siti"]
        plan["dominio"]["numero"] = 1
        plan["dominio"]["note"] = "Dominio .it gratuito (primo periodo)"

        # Server
        plan["server"]["os"] = "Linux"
        plan["server"]["cache"] = "LiteSpeed Cache"
        plan["server"]["cdn"] = "QUIC.cloud Enterprise CDN"
        plan["server"]["spazio_gb"] = cfg["spazio"]
        plan["server"]["supporto"] = "SSD"
        plan["server"]["traffico"] = cfg["traffico"]
        plan["server"]["ftp"] = "incluso"

        # Database
        plan["database"]["numero"] = cfg["db_num"]
        plan["database"]["rdbms"] = "MySQL / MariaDB"
        plan["database"]["backup"] = "Giornaliero automatico (7 giorni)"

        # Servizi del server
        plan["servizi_server"]["php"] = "7.4, 8.x"
        plan["servizi_server"]["dns"] = "incluso"
        plan["servizi_server"]["cron"] = "incluso"
        plan["servizi_server"]["file_manager"] = "Plesk"

        # Sicurezza
        plan["sicurezza"]["ssl"] = "Let's Encrypt gratuito"
        plan["sicurezza"]["http2_3"] = "incluso"
        plan["sicurezza"]["waf"] = "incluso"
        plan["sicurezza"]["antimalware"] = "Scansioni settimanali e quarantena"
        plan["sicurezza"]["ssh"] = "incluso"
        plan["sicurezza"]["antiddos"] = "incluso"
        plan["sicurezza"]["blocco_bot_ai"] = "Anti-bot WebShield"
        plan["sicurezza"]["backup"] = "Giornaliero (conservazione 7 giorni)"

        # Assistenza ed Extra
        plan["assistenza"]["telefono"] = "incluso (800 137 230)"
        plan["assistenza"]["email"] = "incluso"
        plan["assistenza"]["ticket"] = "Chat 24/7 e ticket"
        plan["assistenza"]["guide"] = "presenti online"
        plan["extra"] = f"Data center nei Paesi Bassi (Groningen, ex Google), Plesk, {cfg['supporto_livello']}"

        risultati.append(plan)

    return risultati

