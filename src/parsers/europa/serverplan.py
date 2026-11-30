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

def parse_serverplan(html: str, target: dict) -> list:
    """
    Estrae i dati dei piani Hosting Linux di ServerPlan 
    (Starterkit, Startup, Enterprise, Enterprise Plus) e li mappa sullo schema 
    del foglio 'Hostinh Eurtopa'.
    """
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True)

    # Configurazione dei 4 piani Hosting Linux di ServerPlan (prezzi annuali € IVA escl.)
    piani_config = [
        {
            "key": "starterkit",
            "name": "Starterkit",
            "default_promo": 24.00,
            "default_regime": 24.00,
            "siti_web_num": 1,
            "spazio_web_gb": 5,
            "db_num": 1,
            "redis": "n.d.",
            "ssh": "incluso"
        },
        {
            "key": "startup",
            "name": "Startup",
            "default_promo": 38.00,
            "default_regime": 55.00,
            "siti_web_num": 1,
            "spazio_web_gb": 20,
            "db_num": 5,
            "redis": "n.d.",
            "ssh": "incluso"
        },
        {
            "key": "enterprise",
            "name": "Enterprise",
            "default_promo": 85.00,
            "default_regime": 120.00,
            "siti_web_num": "Nessun limite",
            "spazio_web_gb": 50,
            "db_num": "Nessun limite",
            "redis": "incluso",
            "ssh": "incluso"
        },
        {
            "key": "enterprise plus",
            "name": "Enterprise Plus",
            "default_promo": 145.00,
            "default_regime": 225.00,
            "siti_web_num": "Nessun limite",
            "spazio_web_gb": 100,
            "db_num": "Nessun limite",
            "redis": "incluso",
            "ssh": "incluso"
        }
    ]

    # Ricerca blocchi/colonne dei piani nell'HTML per aggiornare dinamicamente i prezzi
    plan_blocks = {}
    for el in soup.select('.plan-box, .product-card, .hosting-plan, .pricing-col, [data-plan], .card'):
        el_text = el.get_text(" ", strip=True).lower()
        # Controlla prima 'enterprise plus' per evitare match parziali con 'enterprise'
        for tier in sorted(piani_config, key=lambda x: len(x["key"]), reverse=True):
            if tier["key"] in el_text and tier["key"] not in plan_blocks:
                plan_blocks[tier["key"]] = el.get_text(" ", strip=True)

    plans = []

    for tier in piani_config:
        plan = get_base_plan_template()
        block_text = plan_blocks.get(tier["key"], "")

        # Estrazione prezzi dal blocco specifico (se presenti), altrimenti fallback
        promo_price = tier["default_promo"]
        regime_price = tier["default_regime"]

        if block_text:
            prices = re.findall(r'(\d+[.,]\d{2})\s*€|€\s*(\d+[.,]\d{2})', block_text)
            flat_prices = [float((p[0] or p[1]).replace(',', '.')) for p in prices]
            if flat_prices:
                promo_price = min(flat_prices)
                if len(flat_prices) > 1:
                    regime_price = max(flat_prices)
                else:
                    regime_price = promo_price

        # Mappatura completa sullo schema del foglio "Hostinh Eurtopa"
        plan.update({
            # Intestazione e Link (Righe 1-6)
            "provider": "SERVERPLAN",
            "link_piani": target.get("url", "https://serverplan.com"),
            "privacy_policy": "https://serverplan.com",
            "gdpr": "https://serverplan.com",
            "condizioni_generali": "https://serverplan.com",
            "piano": tier["name"],

            # Costo € IVA escl. (Righe 7-11)
            "costo_offerta": promo_price,
            "durata_offerta": "12 mesi",
            "costo_regime": regime_price,
            "fatturazione": "Annuale",
            "obbligo": "Annuale",

            # Siti WEB (Righe 12-13)
            "siti_web_num": tier["siti_web_num"],
            "statistiche": "incluso (AWStats)",

            # DOMINIO (Righe 14-17)
            "dominio_num": 1,
            "dominio_note": "gratis per sempre",
            "dominio_costo_def": "1 (incl. Al rinnovo)",
            "dominio_blocco_authority": "incluso",

            # SERVER (Righe 18-27)
            "sistema_operativo": "Linux (CloudLinux)",
            "cache": "LiteSpeed Cache",
            "cdn": "opzionale (Cloudflare)",
            "larghezza_banda": "1 Gbit/s",
            "spazio_web_gb": tier["spazio_web_gb"],
            "tipo_supporto": "NVMe SSD",
            "traffico": "illimitato",
            "account_ftp": "incluso (FTPS / SFTP)",
            "web_server": "LiteSpeed",
            "hardware_enterprise": "incluso",

            # DATABASE (Righe 28-33)
            "db_num": tier["db_num"],
            "db_rdbms": "MySQL / MariaDB",
            "db_spazio_gb": "condiviso nello spazio web",
            "db_supporto": "NVMe SSD",
            "db_versione": "MySQL 8 / MariaDB 10",
            "db_backup": "Automatici giornalieri",

            # SERVIZI DEL SERVER (Righe 34-49)
            "php": "7.4, 8.0, 8.1, 8.2, 8.3",
            "php_opcache": "incluso",
            "redis": tier["redis"],
            "php_apcu": "incluso",
            "php_ini": "incluso",
            "supporto_php": "ImageMagick, IonCube, Sodium, Zlib, cURL, GD Library, .htaccess, Mod_rewrite, Gzip",
            "perl": "incluso",
            "python": "3.x",
            "ruby": "n.d.",
            "url_rewrite": "incluso",
            "verifica_php_mail": "incluso",
            "pannello_dns": "incluso (cPanel)",
            "processi_cron": "incluso",
            "redirect_sottodomini": "incluso",
            "whois_privacy": "incluso (GDPR)",
            "file_manager": "incluso (cPanel)",

            # SICUREZZA (Righe 50-62)
            "ssl_dv": "incluso (Let's Encrypt)",
            "http2_http3": "incluso",
            "certificazioni_sicurezza": "ISO 9001, ISO 27001",
            "disaster_recovery": "incluso",
            "isolamento_applicativo": "incluso (CageFS / CloudLinux)",
            "waf": "incluso (Imunify360 / ModSecurity)",
            "fixing_vulnerabilita_cms": "incluso (Patchman / Imunify360)",
            "rilevamento_malware": "incluso (Imunify360)",
            "limita_accesso_ftp": "incluso",
            "ssh": tier["ssh"],
            "anti_ddos": "incluso",
            "blocco_bot_ai": "n.d.",
            "backup_spazio_web": "Automatici giornalieri (JetBackup)",

            # ASSISTENZA (Righe 63-66)
            "supporto_telefonico": "Incluso in italiano",
            "assistenza_email": "24/7",
            "assistenza_ticket": "24/7 (risposta garantita)",
            "guide": "presenti online",

            # CARATTERISTICHE EXTRA (Riga 67)
            "caratteristiche_extra": "Data center in Italia (SUPERNAP / Milano), cPanel incluso, Migrazione gratuita"
        })

        plans.append(plan)

    return plans
