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

def parse_infomaniak(html: str, target: dict) -> list:
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True)

    piani_config = [
        {
            "nome": "Hosting Web",
            "offerta": _extract_price(text, r"Hosting Web.*?CHF\s*(\d+[,.]\d{2})", 10.91),
            "regime": _extract_price(text, r"Hosting Web.*?CHF\s*(\d+[,.]\d{2})", 10.91),
            "email_note": "1 indirizzo e-mail gratuito"
        },
        {
            "nome": "Web + Mail",
            "offerta": _extract_price(text, r"Web \+ Mail.*?CHF\s*(\d+[,.]\d{2})", 13.20),
            "regime": _extract_price(text, r"Web \+ Mail.*?CHF\s*(\d+[,.]\d{2})", 13.20),
            "email_note": "5 indirizzi e-mail inclusi"
        }
    ]

    risultati = []
    for cfg in piani_config:
        plan = get_base_plan_template("Infomaniak", "Europa", cfg["nome"], target)

        # Costo (valuta nativa CHF sulla pagina Infomaniak)
        plan["costo"]["offerta"] = cfg["offerta"]
        plan["costo"]["durata_offerta"] = "30 giorni gratuiti"
        plan["costo"]["regime"] = cfg["regime"]
        plan["costo"]["fatturazione"] = "Mensile o Annuale"
        plan["costo"]["obbligo"] = "Nessuno / Annuale"

        # Siti web e Dominio
        plan["siti_web"]["numero"] = "20"
        plan["dominio"]["numero"] = 0
        plan["dominio"]["note"] = "Da registrare separatamente"

        # Server
        plan["server"]["os"] = "Linux"
        plan["server"]["spazio_gb"] = 250
        plan["server"]["supporto"] = "SSD"
        plan["server"]["traffico"] = "illimitato"
        plan["server"]["ftp"] = "incluso"
        plan["server"]["web_server"] = "Apache"

        # Database
        plan["database"]["numero"] = "illimitati"
        plan["database"]["rdbms"] = "MySQL / MariaDB"
        plan["database"]["spazio_gb"] = "illimitato"
        plan["database"]["backup"] = "Automatico in altro datacenter"

        # Servizi del server
        plan["servizi_server"]["php"] = "Ultime versioni PHP"
        plan["servizi_server"]["dns"] = "incluso (FastAnycast opzionale)"
        plan["servizi_server"]["cron"] = "incluso"
        plan["servizi_server"]["whois_privacy"] = "opzionale"
        plan["servizi_server"]["file_manager"] = "Console Infomaniak Manager"

        # Sicurezza
        plan["sicurezza"]["ssl"] = "Let's Encrypt gratuito / EV Sectigo"
        plan["sicurezza"]["certificazioni"] = "ISO 27001"
        plan["sicurezza"]["disaster_recovery"] = "Backup su altro datacenter in Svizzera"
        plan["sicurezza"]["cms_patching"] = "incluso"
        plan["sicurezza"]["antimalware"] = "Antivirus e scanner malware in tempo reale"
        plan["sicurezza"]["ssh"] = "incluso"
        plan["sicurezza"]["antiddos"] = "Arbor Networks"
        plan["sicurezza"]["backup"] = "Automatico (ripristino fino a 7 giorni)"

        # Assistenza ed Extra
        plan["assistenza"]["telefono"] = "incluso (7/7 dalle 6:00 alle 21:00)"
        plan["assistenza"]["email"] = "incluso"
        plan["assistenza"]["ticket"] = "incluso"
        plan["assistenza"]["guide"] = "presenti online"
        plan["extra"] = f"Data center in Svizzera, 100% energia rinnovabile, {cfg['email_note']}"

        risultati.append(plan)

    return risultati
