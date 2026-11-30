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

def parse_hetzner(html: str, target: dict) -> list:
    """
    Estrae i dati dei piani Webhosting (S/Level 1, M/Level 4, L/Level 9, XL/Level 19) 
    da Hetzner e li mappa sullo schema del foglio 'Hostinh Eurtopa'.
    """
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True)

    # Configurazione dei piani Hetzner (Level 1, 4, 9, 19 -> S, M, L, XL)
    # Nota: Hetzner non applica prezzi promo temporanei ma tariffe fisse mensili.
    hetzner_tiers = [
        {
            "key": "level 1",
            "alias": "s",
            "name": "Web Hosting Level 1 (S)",
            "default_price": 1.76,  # € IVA escl. (circa 2.09€ IVA incl. 19% DE)
            "spazio_web_gb": 10,
            "db_num": 1,
            "siti_web_num": 1,
            "dominio_num": 1,
            "ssh": "N.D.",
            "cron": "N.D."
        },
        {
            "key": "level 4",
            "alias": "m",
            "name": "Web Hosting Level 4 (M)",
            "default_price": 4.12,
            "spazio_web_gb": 50,
            "db_num": 5,
            "siti_web_num": 1,
            "dominio_num": 1,
            "ssh": "incluso",
            "cron": "incluso (3)"
        },
        {
            "key": "level 9",
            "alias": "l",
            "name": "Web Hosting Level 9 (L)",
            "default_price": 8.32,
            "spazio_web_gb": 100,
            "db_num": 25,
            "siti_web_num": 1,
            "dominio_num": 3,
            "ssh": "incluso",
            "cron": "incluso (10)"
        },
        {
            "key": "level 19",
            "alias": "xl",
            "name": "Web Hosting Level 19 (XL)",
            "default_price": 16.72,
            "spazio_web_gb": 300,
            "db_num": 50,
            "siti_web_num": 1,
            "dominio_num": 6,
            "ssh": "incluso",
            "cron": "incluso (20)"
        }
    ]

    # Ricerca blocchi nell'HTML per estrarre prezzi aggiornati
    plan_blocks = {}
    for el in soup.select('.product-box, .pricing-card, .plan, [data-product], tr, .card'):
        el_text = el.get_text(" ", strip=True).lower()
        for tier in hetzner_tiers:
            if (tier["key"] in el_text or f"webhosting {tier['alias']}" in el_text) and tier["key"] not in plan_blocks:
                plan_blocks[tier["key"]] = el.get_text(" ", strip=True)

    plans = []

    for tier in hetzner_tiers:
        plan = get_base_plan_template()
        block_text = plan_blocks.get(tier["key"], "")

        # Estrazione prezzo dal blocco specifico o fallback
        price = _extract_price(
            block_text,
            r'(?:€|EUR)?\s*(\d+[.,]\d{2})\s*(?:€|EUR|/mo|/mese)?',
            tier["default_price"]
        )

        # Mappatura completa sullo schema del foglio "Hostinh Eurtopa"
        plan.update({
            # Intestazione e Link (Righe 1-6)
            "provider": "HETZNER",
            "link_piani": target.get("url", "https://hetzner.com"),
            "privacy_policy": "https://hetzner.com",
            "gdpr": "https://hetzner.com",
            "condizioni_generali": "https://hetzner.com",
            "piano": tier["name"],

            # Costo € IVA escl. (Righe 7-11)
            "costo_offerta": price,
            "durata_offerta": "Nessuna promo (prezzo fisso)",
            "costo_regime": price,
            "fatturazione": "Mensile",
            "obbligo": "Mensile (nessun vincolo annuale)",

            # Siti WEB (Righe 12-13)
            "siti_web_num": tier["siti_web_num"],
            "statistiche": "incluso (Webalizer)",

            # DOMINIO (Righe 14-17)
            "dominio_num": tier["dominio_num"],
            "dominio_note": "incluso (.de, .com, .net, .org, .eu, .info, .biz)",
            "dominio_costo_def": "incluso nel canone",
            "dominio_blocco_authority": "incluso",

            # SERVER (Righe 18-27)
            "sistema_operativo": "Linux",
            "cache": "n.d.",
            "cdn": "n.d.",
            "larghezza_banda": "1 Gbit/s",
            "spazio_web_gb": tier["spazio_web_gb"],
            "tipo_supporto": "NVMe SSD",
            "traffico": "illimitato",
            "account_ftp": "incluso (FTPS / SFTP)",
            "web_server": "Apache",
            "hardware_enterprise": "incluso",

            # DATABASE (Righe 28-33)
            "db_num": tier["db_num"],
            "db_rdbms": "MySQL / MariaDB / PostgreSQL",
            "db_spazio_gb": "condiviso nello spazio web",
            "db_supporto": "NVMe SSD",
            "db_versione": "MySQL 8 / MariaDB 10 / PostgreSQL 15",
            "db_backup": "Automatici giornalieri",

            # SERVIZI DEL SERVER (Righe 34-49)
            "php": "8.1, 8.2, 8.3, 8.4",
            "php_opcache": "incluso",
            "redis": "n.d.",
            "php_apcu": "incluso",
            "php_ini": "incluso",
            "supporto_php": "ImageMagick, IonCube, Zlib, cURL, GD Library, .htaccess, Mod_rewrite, Gzip",
            "perl": "incluso",
            "python": "3.x",
            "ruby": "incluso",
            "url_rewrite": "incluso",
            "verifica_php_mail": "incluso",
            "pannello_dns": "incluso (konsoleH)",
            "processi_cron": tier["cron"],
            "redirect_sottodomini": "incluso",
            "whois_privacy": "incluso (GDPR)",
            "file_manager": "incluso (WebFTP)",

            # SICUREZZA (Righe 50-62)
            "ssl_dv": "incluso (Let's Encrypt)",
            "http2_http3": "HTTP/2 incluso",
            "certificazioni_sicurezza": "ISO 27001",
            "disaster_recovery": "RAID / Backup giornalieri",
            "isolamento_applicativo": "incluso",
            "waf": "n.d.",
            "fixing_vulnerabilita_cms": "n.d.",
            "rilevamento_malware": "n.d.",
            "limita_accesso_ftp": "incluso (FTPS/SFTP)",
            "ssh": tier["ssh"],
            "anti_ddos": "incluso",
            "blocco_bot_ai": "n.d.",
            "backup_spazio_web": "Automatici giornalieri (14 giorni)",

            # ASSISTENZA (Righe 63-66)
            "supporto_telefonico": "Orario lavorativo (DE/EN)",
            "assistenza_email": "24/7 (DE/EN)",
            "assistenza_ticket": "24/7 (DE/EN)",
            "guide": "presenti online (Hetzner Docs)",

            # CARATTERISTICHE EXTRA (Riga 67)
            "caratteristiche_extra": "Data center in Germania / Finlandia (100% energia rinnovabile), pannello konsoleH"
        })

        plans.append(plan)

    return plans
