from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fpdf import FPDF
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

def collect_all_plans() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for json_path in sorted(DATA_DIR.glob("*.json")):
        content = json_path.read_text(encoding="utf-8").strip()
        if not content:
            continue
        try:
            raw = json.loads(content)
        except json.JSONDecodeError:
            print(f"[SKIP] File JSON vuoto o non valido: {json_path.name}")
            continue

        if not isinstance(raw, dict):
            continue

        continente_default = raw.get("continente", json_path.stem).capitalize()
        providers = raw.get("provider") if isinstance(raw.get("provider"), list) else []

        for prov in providers:
            if not isinstance(prov, dict):
                continue
            piani = prov.get("piani")
            if not isinstance(piani, list):
                continue

            for plan in piani:
                if not isinstance(plan, dict):
                    continue
                costo = plan.get("costo") or {}
                siti = plan.get("siti_web") or {}
                dominio = plan.get("dominio") or {}
                server = plan.get("server") or {}
                db = plan.get("database") or {}
                sicurezza = plan.get("sicurezza") or {}
                assistenza = plan.get("assistenza") or {}

                rows.append(
                    {
                        "Continente": _clean_text(plan.get("continente"), continente_default),
                        "Provider": _clean_text(plan.get("provider") or prov.get("nome")),
                        "Piano": _clean_text(plan.get("piano")),
                        "Prezzo Offerta (€)": _to_float(costo.get("offerta")),
                        "Durata Offerta": _clean_text(costo.get("durata_offerta")),
                        "Prezzo Regime (€)": _to_float(costo.get("regime")),
                        "Fatturazione": _clean_text(costo.get("fatturazione")),
                        "Obbligo": _clean_text(costo.get("obbligo")),
                        "Siti Web": _clean_text(siti.get("numero")),
                        "Dominio Incluso": _clean_text(dominio.get("note")),
                        "Spazio GB": _clean_text(server.get("spazio_gb")),
                        "Storage": _clean_text(server.get("supporto")),
                        "Traffico": _clean_text(server.get("traffico")),
                        "Cache": _clean_text(server.get("cache")),
                        "CDN": _clean_text(server.get("cdn")),
                        "Database": _clean_text(db.get("numero")),
                        "RDBMS": _clean_text(db.get("rdbms")),
                        "SSL": _clean_text(sicurezza.get("ssl")),
                        "SSH": _clean_text(sicurezza.get("ssh")),
                        "Backup": _clean_text(sicurezza.get("backup")),
                        "Anti-DDoS": _clean_text(sicurezza.get("antiddos")),
                        "Assistenza": _clean_text(assistenza.get("ticket")),
                        "Link Piani": _clean_text(plan.get("link_piani") or prov.get("url_piani")),
                    }
                )
    return rows
