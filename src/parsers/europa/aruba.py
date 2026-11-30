import re
from bs4 import BeautifulSoup
from parsers.base_schema import get_base_plan_template

def parse_aruba(html: str, target: dict) -> list:
    """
    Estrae i dati dei piani Aruba (Basic, Easy, Advanced) mappandoli 
    sulla struttura esatta del foglio 'Hostinh Eurtopa'.
    """
    soup = BeautifulSoup(html, 'html.parser')
    
    # Definizione dei 3 piani target di Aruba con i valori base dallo schema
    aruba_tiers = [
        {
            "key": "basic",
            "name": "Hosting Linux Basic",
            "default_promo": 9.90,
            "default_regime": 34.99,
            "statistiche": "opzionale",
            "cdn": "n.d.",
            "db_num": "5 (opzionale)",
            "ssh": "N.D."
        },
        {
            "key": "easy",
            "name": "Hosting Linux Easy",
            "default_promo": 9.90,
            "default_regime": 59.99,
            "statistiche": "incluso",
            "cdn": "incluso",
            "db_num": 5,
            "ssh": "N.D."
        },
        {
            "key": "advanced",
            "name": "Hosting Linux Advanced",
            "default_promo": 19.90,
            "default_regime": 79.99,
            "statistiche": "incluso",
            "cdn": "incluso",
            "db_num": 5,
            "ssh": "incluso"
        }
    ]

    # Ricerca blocchi/colonne dei piani nell'HTML per aggiornare dinamicamente i prezzi
    plan_blocks = {}
    for el in soup.select('.product-card, .hosting-plan, .plan-column, [data-plan], th, .card'):
        text = el.get_text(" ", strip=True).lower()
        for tier in aruba_tiers:
            if tier["key"] in text and tier["key"] not in plan_blocks:
                # Risali al contenitore padre se l'elemento è solo l'intestazione
                container = el.find_parent(['div', 'section', 'article']) or el
                plan_blocks[tier["key"]] = container

    plans = []

    for tier in aruba_tiers:
        plan = get_base_plan_template()
        block = plan_blocks.get(tier["key"])

        # Estrazione dinamica prezzi dall'HTML (se presenti), altrimenti fallback
        promo_price = tier["default_promo"]
        regime_price = tier["default_regime"]
        
        if block:
            block_text = block.get_text(" ", strip=True)
            prices = re.findall(r'(\d+[.,]\d{2})\s*€|€\s*(\d+[.,]\d{2})', block_text)
            flat_prices = [float((p[0] or p[1]).replace(',', '.')) for p in prices]
            if flat_prices:
                promo_price = min(flat_prices)
                if len(flat_prices) > 1:
                    regime_price = max(flat_prices)

        # Mappatura completa sullo schema del foglio "Hostinh Eurtopa"
        plan.update({
            # Intestazione e Link (Righe 1-6)
            "provider": "ARUBA",
            "link_piani": target.get("url", "https://aruba.it"),
            "privacy_policy": "https://aruba.it",
            "gdpr": "https://aruba.it",
            "condizioni_generali": "https://aruba.it",
            "piano": tier["name"],

            # Costo € IVA escl. (Righe 7-11)
            "costo_offerta": promo_price,
            "durata_offerta": "12 mesi",
            "costo_regime": regime_price,
            "fatturazione": "Annuale",
            "obbligo": "Annuale",

            # Siti WEB (Righe 12-13)
            "siti_web_num": None,  # Vuoto nello schema Aruba
            "statistiche": tier["statistiche"],

            # DOMINIO (Righe 14-17)
            "dominio_num": 1,
            "dominio_note": "anno",
            "dominio_costo_def": "1 (incl. Al rinnovo)",
            "dominio_blocco_authority": "incluso",

            # SERVER (Righe 18-27)
            "sistema_operativo": "Linux",
            "cache": "HiSpeed con AI",
            "cdn": tier["cdn"],
            "larghezza_banda": "2 Gbit/s best effort",
            "spazio_web_gb": "illimitati",
            "tipo_supporto": "SSD",
            "traffico": "illimitati",
            "account_ftp": "incluso",
            "web_server": "Apache 2.4",
            "hardware_enterprise": "incluso",

            # DATABASE (Righe 28-33)
            "db_num": tier["db_num"],
            "db_rdbms": "MySQL",
            "db_spazio_gb": "1 (spazio totale sui DB)",
            "db_supporto": "SSD",
            "db_versione": 8,
            "db_backup": None,

            # SERVIZI DEL SERVER (Righe 34-49)
            "php": "8.0, 8.1, 8.2, 8.3, 8.4, 8.5",
            "php_opcache": "incluso",
            "redis": "incluso",
            "php_apcu": "incluso",
            "php_ini": "incluso",
            "supporto_php": "ImageMagick, IonCube, Sodium, Zlib, cURL, GD Library, .htaccess, Mod_rewrite, Mod_expire, Gzip",
            "perl": "5.16",
            "python": "2.7, 3.x",
            "ruby": "2.7 .x",
            "url_rewrite": "incluso",
            "verifica_php_mail": "incluso",
            "pannello_dns": "incluso",
            "processi_cron": "incluso",
            "redirect_sottodomini": "incluso",
            "whois_privacy": "opzionale",
            "file_manager": "incluso",

            # SICUREZZA (Righe 50-62)
            "ssl_dv": "incluso e preinstallato",
            "http2_http3": "incluso",
            "certificazioni_sicurezza": "Iso9000 27001 14000 50001",
            "disaster_recovery": "incluso",
            "isolamento_applicativo": "incluso",
            "waf": "incluso",
            "fixing_vulnerabilita_cms": "incluso",
            "rilevamento_malware": "incluso",
            "limita_accesso_ftp": "incluso",
            "ssh": tier["ssh"],
            "anti_ddos": "incluso",
            "blocco_bot_ai": "incluso",
            "backup_spazio_web": "1-7 giorni",

            # ASSISTENZA (Righe 63-66)
            "supporto_telefonico": "Assistenza gratuita 24/7",
            "assistenza_email": "Assistenza gratuita 24/7",
            "assistenza_ticket": "Assistenza gratuita 24/7",
            "guide": "presenti online",

            # CARATTERISTICHE EXTRA (Riga 67)
            "caratteristiche_extra": "Data center Rating 4 in Italia"
        })

        plans.append(plan)

    return plans
