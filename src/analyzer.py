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

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def _clean_text(value: Any, default: str = "n.d.") -> str:
    if value is None:
        return default
    text = str(value).strip()
    return text if text else default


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


def export_xlsx(rows: list[dict[str, Any]], output_path: Path) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Confronto Hosting"

    if not rows:
        ws.append(["Nessun piano disponibile"])
        wb.save(output_path)
        return

    headers = list(rows[0].keys())
    ws.append(headers)

    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for row_data in rows:
        ws.append([row_data[h] for h in headers])

    price_cols = {idx + 1 for idx, h in enumerate(headers) if "Prezzo" in h}
    for row_idx in range(2, len(rows) + 2):
        for col_idx in price_cols:
            cell = ws.cell(row=row_idx, column=col_idx)
            if isinstance(cell.value, (int, float)):
                cell.number_format = "#,##0.00 €"

    for col_idx, header in enumerate(headers, start=1):
        max_len = len(header)
        for row_idx in range(2, len(rows) + 2):
            val = ws.cell(row=row_idx, column=col_idx).value
            if val is not None:
                max_len = max(max_len, len(str(val)))
        ws.column_dimensions[get_column_letter(col_idx)].width = min(max_len + 4, 42)

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(rows) + 1}"
    wb.save(output_path)


class ComparisonPDF(FPDF):
    def header(self) -> None:
        self.set_font("Helvetica", "B", 13)
        self.cell(0, 8, "GHCT - Confronto Piani Hosting", new_x="LMARGIN", new_y="NEXT", align="L")
        self.set_font("Helvetica", "", 8)
        updated = datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M UTC")
        self.cell(0, 5, f"Aggiornato al: {updated}", new_x="LMARGIN", new_y="NEXT", align="L")
        self.ln(2)

    def footer(self) -> None:
        self.set_y(-12)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 8, f"Pagina {self.page_no()}/{{nb}}", align="C")


def _pdf_safe(text: Any) -> str:
    s = _clean_text(text)
    s = s.replace("€", "EUR").replace("–", "-").replace("—", "-")
    return s.encode("latin-1", errors="replace").decode("latin-1")


def export_pdf(rows: list[dict[str, Any]], output_path: Path) -> None:
    pdf = ComparisonPDF(orientation="L", unit="mm", format="A4")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    columns = [
        ("Provider", 30),
        ("Piano", 30),
        ("Offerta", 22),
        ("Regime", 22),
        ("Siti", 28),
        ("Spazio GB", 22),
        ("Database", 24),
        ("CDN", 34),
        ("SSL", 35),
        ("Backup", 30),
    ]

    def draw_table_header() -> None:
        pdf.set_fill_color(31, 78, 120)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 8)
        for label, width in columns:
            pdf.cell(width, 7, label, border=1, align="C", fill=True)
        pdf.ln()
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Helvetica", "", 7.5)

    draw_table_header()

    for idx, r in enumerate(rows):
        if pdf.get_y() > 182:
            pdf.add_page()
            draw_table_header()

        fill = idx % 2 == 1
        pdf.set_fill_color(242, 245, 249)

        off = f"{r['Prezzo Offerta (€)']:.2f} EUR" if r["Prezzo Offerta (€)"] is not None else "n.d."
        reg = f"{r['Prezzo Regime (€)']:.2f} EUR" if r["Prezzo Regime (€)"] is not None else "n.d."

        values = [
            (_pdf_safe(r["Provider"])[:18], 30, "L"),
            (_pdf_safe(r["Piano"])[:18], 30, "L"),
            (_pdf_safe(off), 22, "R"),
            (_pdf_safe(reg), 22, "R"),
            (_pdf_safe(r["Siti Web"])[:17], 28, "C"),
            (_pdf_safe(r["Spazio GB"])[:12], 22, "C"),
            (_pdf_safe(r["Database"])[:14], 24, "C"),
            (_pdf_safe(r["CDN"])[:21], 34, "L"),
            (_pdf_safe(r["SSL"])[:22], 35, "L"),
            (_pdf_safe(r["Backup"])[:19], 30, "L"),
        ]

        for val, width, align in values:
            pdf.cell(width, 6.5, val, border=1, align=align, fill=fill)
        pdf.ln()

    pdf.output(str(output_path))


def run_export() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    rows = collect_all_plans()
    xlsx_path = DATA_DIR / "ghct_confronto.xlsx"
    pdf_path = DATA_DIR / "ghct_confronto.pdf"

    export_xlsx(rows, xlsx_path)
    export_pdf(rows, pdf_path)
    print(f"Esportati {len(rows)} piani in:\n- {xlsx_path}\n- {pdf_path}")


if __name__ == "__main__":
    run_export()
