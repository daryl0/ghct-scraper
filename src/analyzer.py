from __future__ import annotations

import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

EXPECTED_TOP_KEYS = {
    "provider",
    "continente",
    "link_piani",
    "privacy_policy",
    "protezione_dati",
    "condizioni_generali",
    "piano",
    "costo",
    "siti_web",
    "dominio",
    "server",
    "database",
    "servizi_server",
    "sicurezza",
    "assistenza",
    "extra",
}


def _to_float(value: Any) -> float | None:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    if isinstance(value, str):
        match = re.search(r"(\d+(?:[.,]\d+)?)", value.replace(" ", ""))
        if match:
            try:
                return float(match.group(1).replace(",", "."))
            except ValueError:
                return None
    return None


def _parse_gb(value: Any) -> float | None:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value) if value > 0 else None
    if isinstance(value, str):
        s = value.strip().lower()
        if not s or s == "n.d." or "illimitat" in s:
            return None
        match = re.search(r"(\d+(?:[.,]\d+)?)\s*(tb|gb|mb)?", s)
        if not match:
            return None
        num = float(match.group(1).replace(",", "."))
        unit = (match.group(2) or "gb").lower()
        if unit == "tb":
            return num * 1024.0
        if unit == "mb":
            return num / 1024.0
        return num
    return None


def audit_plan(plan: dict[str, Any]) -> dict[str, Any]:
    missing_keys = sorted(EXPECTED_TOP_KEYS - set(plan.keys()))
    costo = plan.get("costo") if isinstance(plan.get("costo"), dict) else {}
    server = plan.get("server") if isinstance(plan.get("server"), dict) else {}

    offerta = _to_float(costo.get("offerta"))
    regime = _to_float(costo.get("regime"))
    spazio_gb = _parse_gb(server.get("spazio_gb"))

    eur_per_gb_regime = (
        round(regime / spazio_gb, 4) if (regime is not None and spazio_gb) else None
    )
    eur_per_gb_offerta = (
        round(offerta / spazio_gb, 4) if (offerta is not None and spazio_gb) else None
    )

    warnings: list[str] = []
    if missing_keys:
        warnings.append(f"Chiavi mancanti: {', '.join(missing_keys)}")
    if regime is None:
        warnings.append("Prezzo a regime non numerico o mancante")
    if offerta is not None and regime is not None and offerta > regime:
        warnings.append(f"Offerta ({offerta}) superiore al regime ({regime})")

    return {
        "piano": plan.get("piano", "n.d."),
        "offerta": offerta,
        "regime": regime,
        "spazio_gb": spazio_gb,
        "eur_per_gb_offerta": eur_per_gb_offerta,
        "eur_per_gb_regime": eur_per_gb_regime,
        "warnings": warnings,
    }


def analyze_continent_file(json_path: Path) -> dict[str, Any]:
    raw = json.loads(json_path.read_text(encoding="utf-8"))
    providers = raw.get("provider") if isinstance(raw.get("provider"), list) else []

    empty_providers: list[str] = []
    plan_audits: list[dict[str, Any]] = []
    all_regimes: list[float] = []
    all_offers: list[float] = []

    for prov in providers:
        prov_name = prov.get("nome") or prov.get("id") or "unknown"
        piani = prov.get("piani")
        if not isinstance(piani, list) or len(piani) == 0:
            empty_providers.append(prov_name)
            continue

        for plan in piani:
            if not isinstance(plan, dict):
                continue
            audit = audit_plan(plan)
            audit["provider"] = prov_name
            plan_audits.append(audit)
            if audit["regime"] is not None:
                all_regimes.append(audit["regime"])
            if audit["offerta"] is not None:
                all_offers.append(audit["offerta"])

    total_warnings = sum(len(p["warnings"]) for p in plan_audits)

    return {
        "continente": raw.get("continente", json_path.stem),
        "ultimo_aggiornamento": raw.get("ultimo_aggiornamento"),
        "file": json_path.name,
        "provider_totali": len(providers),
        "provider_senza_piani": empty_providers,
        "piani_totali": len(plan_audits),
        "prezzo_offerta_min": min(all_offers) if all_offers else None,
        "prezzo_offerta_max": max(all_offers) if all_offers else None,
        "prezzo_regime_min": min(all_regimes) if all_regimes else None,
        "prezzo_regime_max": max(all_regimes) if all_regimes else None,
        "anomalie_piani": total_warnings,
        "dettaglio_piani": plan_audits,
    }


def get_previous_json_from_git(rel_path: str) -> dict[str, Any] | None:
    try:
        res = subprocess.run(
            ["git", "show", f"HEAD:{rel_path}"],
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            check=True,
        )
        return json.loads(res.stdout)
    except Exception:
        return None


def compare_with_head(json_path: Path) -> dict[str, Any]:
    rel = str(json_path.relative_to(BASE_DIR)).replace("\\", "/")
    prev = get_previous_json_from_git(rel)
    curr = json.loads(json_path.read_text(encoding="utf-8"))

    if prev is None:
        return {"status": "no_baseline", "changed_providers": []}

    prev_map = {
        (p.get("id") or p.get("nome")): p.get("piani")
        for p in (prev.get("provider") or [])
        if isinstance(p, dict)
    }
    curr_map = {
        (p.get("id") or p.get("nome")): p.get("piani")
        for p in (curr.get("provider") or [])
        if isinstance(p, dict)
    }

    changed: list[str] = []
    for key in sorted(set(prev_map.keys()) | set(curr_map.keys())):
        if prev_map.get(key) != curr_map.get(key):
            changed.append(str(key))

    return {
        "status": "compared_to_head",
        "changed_providers": changed,
    }


def run_analysis(write_report: bool = False) -> dict[str, Any]:
    files = sorted(DATA_DIR.glob("*.json"))
    continents_report: dict[str, Any] = {}

    for f in files:
        if f.name == "analysis_report.json":
            continue
        summary = analyze_continent_file(f)
        summary["diff_vs_head"] = compare_with_head(f)
        continents_report[f.stem] = summary

    report = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "continents": continents_report,
    }

    if write_report:
        out_path = DATA_DIR / "analysis_report.json"
        out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    return report


if __name__ == "__main__":
    result = run_analysis(write_report=True)
    # Stampa una vista compatta senza il dettaglio piano per piano
    compact = {
        "generated_at": result["generated_at"],
        "continents": {
            k: {key: val for key, val in v.items() if key != "dettaglio_piani"}
            for k, v in result["continents"].items()
        },
    }
    print(json.dumps(compact, indent=2, ensure_ascii=False))
