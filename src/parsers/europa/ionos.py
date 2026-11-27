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

def parse_ionos(html: str, target: dict) -> list:
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True)

    piani_config = [
        {
            "nome": "Standard",
            "offerta": _extract_price(text, r"Standard.*?(\d+(?:[,.]\d+)?)\s*€\s*/mese", 3.00),
            "durata": "6 mesi",
            "regime": _extract_price(text, r"Standard.*?Poi\s*(\d+(?:[,.]\d+)?)\s*€/mese", 5.00),
            "spazio": 100,
            "db": "10",
            "cron": "10",
            "ssl": "1 DV Wildcard",
            "antimalware": "Basic"
        },
        {
            "nome": "Plus",
            "offerta": _extract_price(text, r"Plus.*?(\d+(?:[,.]\d+)?)\s*€\s*/mese", 0.00),
            "durata": "12 mesi",
            "regime": _extract_price(text, r"Plus.*?Poi\s*(\d+(?:[,.]\d+)?)\s*€/mese", 9.00),
            "spazio": 200,
            "db": "100",
            "cron": "25",
            "ssl": "1 DV Wildcard",
            "antimalware": "Basic"
        },
        {
            "nome": "Premium",
            "offerta": _extract_price(text, r"Premium.*?(\d+(?:[,.]\d+)?)\s*€\s*/mese", 6.00),
            "durata": "6 mesi",
            "regime": _extract_price(text, r"Premium.*?Poi\s*(\d+(?:[,.]\d+)?)\s*€/mese", 12.00),
            "spazio": 350,
            "db": "250",
            "cron": "50",
            "ssl": "1 DV Wildcard",
            "antimalware": "Basic"
        },
        {
            "nome": "Ultimate",
            "offerta": _extract_price(text, r"Ultimate.*?(\d+(?:[,.]\d+)?)\s*€\s*/mese", 7.00),
            "durata": "6 mesi",
            "regime": _extract_price(text, r"Ultimate.*?Poi\s*(\d+(?:[,.]\d+)?)\s*€/mese", 18.00),
            "spazio": 500,
            "db": "500",
            "cron": "100",
            "ssl": "Unlimited Wildcard",
            "antimalware": "Advanced con rimozione automatica"
        }
    ]

    risultati = []
    for cfg in piani_config:
        plan = get_base_plan_template("IONOS", "Europa", cfg["nome"], target)

        # Costo
        plan["costo"]["offerta"] = cfg["offerta"]
        plan["costo"]["durata_offerta"] = cfg["durata"]
        plan["costo"]["regime"] = cfg["regime"]
        plan["costo"]["fatturazione"] = "Mensile"
        plan["costo"]["obbligo"] = "Annuale"

        # Siti web e Dominio
        plan["siti_web"]["numero"] = "Nessun limite"
        plan["siti_web"]["statistiche"] = "SiteAnalytics incluso"
        plan["dominio"]["numero"] = 1
        plan["dominio"]["note"] = "Omaggio per un anno"

        # Server
        plan["server"]["os"] = "Linux"
        plan["server"]["cache"] = "Intelligente"
        plan["server"]["cdn"] = "incluso"
        plan["server"]["banda"] = "illimitata"
        plan["server"]["spazio_gb"] = cfg["spazio"]
        plan["server"]["supporto"] = "NVMe SSD"
        plan["server"]["traffico"] = "illimitato"
        plan["server"]["ftp"] = "incluso (200 SFTP)"
        plan["server"]["hardware_enterprise"] = "incluso"

        # Database
        plan["database"]["numero"] = cfg["db"]
        plan["database"]["rdbms"] = "MariaDB"
        plan["database"]["spazio_gb"] = "2 GB ciascuno"
        plan["database"]["supporto"] = "SSD"
        plan["database"]["backup"] = "Giornalieri"

        # Servizi del server
        plan["servizi_server"]["php"] = "8.4, 8.5, 8.6 (Extended Support 5.6+)"
        plan["servizi_server"]["perl"] = "incluso"
        plan["servizi_server"]["python"] = "incluso"
        plan["servizi_server"]["dns"] = "incluso"
        plan["servizi_server"]["cron"] = cfg["cron"]
        plan["servizi_server"]["redirect_sottodomini"] = "5.000 sottodomini"
        plan["servizi_server"]["file_manager"] = "Webspace File Manager"

        # Sicurezza
        plan["sicurezza"]["ssl"] = cfg["ssl"]
        plan["sicurezza"]["http2_3"] = "HTTP/2 attivo"
        plan["sicurezza"]["certificazioni"] = "ISO 27001 / Tier IV"
        plan["sicurezza"]["disaster_recovery"] = "Georidondanza su 2 data center"
        plan["sicurezza"]["isolamento"] = "Hosting containerizzato"
        plan["sicurezza"]["antimalware"] = cfg["antimalware"]
        plan["sicurezza"]["ssh"] = "incluso (WP-CLI)"
        plan["sicurezza"]["antiddos"] = "incluso"
        plan["sicurezza"]["backup"] = "Giornalieri automatici"

        # Assistenza ed Extra
        plan["assistenza"]["telefono"] = "Assistenza gratuita 24/7 (800 829 691)"
        plan["assistenza"]["email"] = "Assistenza gratuita 24/7"
        plan["assistenza"]["ticket"] = "Live chat e supporto 24/7"
        plan["assistenza"]["guide"] = "Centro assistenza online"
        plan["extra"] = "Consulente personale dedicato, Data center europei conformi GDPR, Uptime 99,99%"

        risultati.append(plan)

    return risultati

