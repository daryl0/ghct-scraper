def get_base_plan_template(provider_name: str, continente: str, plan_name: str, target_config: dict) -> dict:
    legali = target_config.get("url_legali", {})
    return {
        "provider": provider_name,
        "continente": continente,
        "link_piani": target_config.get("url_piani", ""),
        "privacy_policy": legali.get("privacy", ""),
        "protezione_dati": legali.get("protezione_dati", ""),
        "condizioni_generali": legali.get("condizioni", ""),
        "piano": plan_name,
        "costo": {
            "offerta": None,
            "durata_offerta": "n.d.",
            "regime": None,
            "fatturazione": "n.d.",
            "obbligo": "n.d."
        },
        "siti_web": {
            "numero": "n.d.",
            "statistiche": "n.d."
        },
        "dominio": {
            "numero": 0,
            "note": "n.d.",
            "costo_def": "n.d.",
            "tool_blocco": "n.d."
        },
        "server": {
            "os": "Linux",
            "cache": "n.d.",
            "cdn": "n.d.",
            "banda": "n.d.",
            "spazio_gb": "n.d.",
            "supporto": "n.d.",
            "traffico": "n.d.",
            "ftp": "n.d.",
            "web_server": "n.d.",
            "hardware_enterprise": "n.d."
        },
        "database": {
            "numero": "n.d.",
            "rdbms": "MySQL",
            "spazio_gb": "n.d.",
            "supporto": "n.d.",
            "versione": "n.d.",
            "backup": "n.d."
        },
        "servizi_server": {
            "php": "n.d.",
            "opcache": "n.d.",
            "redis": "n.d.",
            "apcu": "n.d.",
            "php_ini": "n.d.",
            "supporto_php": "n.d.",
            "perl": "n.d.",
            "python": "n.d.",
            "ruby": "n.d.",
            "url_rewrite": "n.d.",
            "test_mail": "n.d.",
            "dns": "n.d.",
            "cron": "n.d.",
            "redirect_sottodomini": "n.d.",
            "whois_privacy": "n.d.",
            "file_manager": "n.d."
        },
        "sicurezza": {
            "ssl": "n.d.",
            "http2_3": "n.d.",
            "certificazioni": "n.d.",
            "disaster_recovery": "n.d.",
            "isolamento": "n.d.",
            "waf": "n.d.",
            "cms_patching": "n.d.",
            "antimalware": "n.d.",
            "limita_ftp": "n.d.",
            "ssh": "n.d.",
            "antiddos": "n.d.",
            "blocco_bot_ai": "n.d.",
            "backup": "n.d."
        },
        "assistenza": {
            "telefono": "n.d.",
            "email": "n.d.",
            "ticket": "n.d.",
            "guide": "n.d."
        },
        "extra": ""
    }
