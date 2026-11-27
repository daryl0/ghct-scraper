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

def parse_scalahosting(html: str, target: dict) -> list:
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True)

    piani_config = [
        {
            "nome": "Mini",
            "offerta": _extract_price(text, r"Mini.*?\$\s*(\d+[,.]\d{2})\s*/mo", 2.95),
            "regime": _extract_price(text, r"Mini.*?\$\s*(\d+[,.]\d{2})/mo when you renew", 11.95),
            "siti": "1",
            "spazio": 10,
            "dominio_num": 0,
            "dominio_note": "Non incluso"
        },
        {
            "nome": "Start",
            "offerta": _extract_price(text, r"Start.*?\$\s*(\d+[,.]\d{2})\s*/mo", 5.95),
            "regime": _extract_price(text, r"Start.*?\$\s*(\d+[,.]\d{2})/mo when you renew", 14.95),
            "siti": "Nessun limite",
            "spazio": 50,
            "dominio_num": 1,
            "dominio_note": "Dominio gratuito incluso"
        },
        {
            "nome": "Advanced",
            "offerta": _extract_price(text, r"Advanced.*?\$\s*(\d+[,.]\d{2})\s*/mo", 9.95),
            "regime": _extract_price(text, r"Advanced.*?\$\s*(\d+[,.]\d{2})/mo when you renew", 19.95),
            "siti": "Nessun limite",
            "spazio": 100,
            "dominio_num": 1,
            "dominio_note": "Dominio gratuito incluso"
        },
        {
            "nome": "Entry Cloud",
            "offerta": _extract_price(text, r"Entry Cloud.*?\$\s*(\d+[,.]\d{2})\s*/mo", 11.21),
            "regime": _extract_price(text, r"Entry Cloud.*?\$\s*(\d+[,.]\d{2})/mo when you renew", 39.95),
            "siti": "Nessun limite",
            "spazio": 50,
            "dominio_num": 1,
            "dominio_note": "Dominio gratuito + IP dedicato"
        }
    ]

    risultati = []
    for cfg in piani_config:
        plan = get_base_plan_template("ScalaHosting", "Europa", cfg["nome"], target)

        # Costo (valuta nativa USD $ sulla pagina ScalaHosting)
        plan["costo"]["offerta"] = cfg["offerta"]
        plan["costo"]["durata_offerta"] = "12 / 36 mesi"
        plan["costo"]["regime"] = cfg["regime"]
        plan["costo"]["fatturazione"] = "Mensile / Annuale / Triennale"
        plan["costo"]["obbligo"] = "1 / 12 / 36 mesi"

        # Siti web e Dominio
        plan["siti_web"]["numero"] = cfg["siti"]
        plan["siti_web"]["statistiche"] = "Google Lighthouse reports (SPanel)"
        plan["dominio"]["numero"] = cfg["dominio_num"]
        plan["dominio"]["note"] = cfg["dominio_note"]

        # Server
        plan["server"]["os"] = "Linux"
        plan["server"]["cache"] = "OpenLiteSpeed / LSCache (su Cloud)"
        plan["server"]["cdn"] = "Integrazione CDN / Cloudflare"
        plan["server"]["banda"] = "illimitata"
        plan["server"]["spazio_gb"] = cfg["spazio"]
        plan["server"]["supporto"] = "NVMe SSD"
        plan["server"]["traffico"] = "illimitato"
        plan["server"]["ftp"] = "FTP con SSL incluso"

        # Database
        plan["database"]["numero"] = "illimitati"
        plan["database"]["rdbms"] = "MySQL"
        plan["database"]["backup"] = "Giornaliero automatico"

        # Servizi del server
        plan["servizi_server"]["php"] = "Più versioni PHP"
        plan["servizi_server"]["php_ini"] = "incluso"
        plan["servizi_server"]["perl"] = "incluso"
        plan["servizi_server"]["python"] = "incluso"
        plan["servizi_server"]["dns"] = "incluso"
        plan["servizi_server"]["cron"] = "incluso"
        plan["servizi_server"]["file_manager"] = "SPanel / cPanel"

        # Sicurezza
        plan["sicurezza"]["ssl"] = "Let's Encrypt gratuito"
        plan["sicurezza"]["waf"] = "Firewall avanzato + SShield AI"
        plan["sicurezza"]["antimalware"] = "Protezione malware in tempo reale"
        plan["sicurezza"]["ssh"] = "incluso (WP-CLI)"
        plan["sicurezza"]["antiddos"] = "Protezione Brute-Force e blocco IP"
        plan["sicurezza"]["backup"] = "Giornalieri automatici offsite"

        # Assistenza ed Extra
        plan["assistenza"]["email"] = "incluso"
        plan["assistenza"]["ticket"] = "Live chat e ticket 24/7"
        plan["assistenza"]["guide"] = "Knowledge base"
        plan["extra"] = "Anytime Unconditional Money-back Guarantee, Uptime 99,9%, Migrazione gratuita"

        risultati.append(plan)

    return risultati

