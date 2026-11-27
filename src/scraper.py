import importlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright

# Assicura che la cartella src sia nel path per gli import
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR / "src"))

def fetch_rendered_html(browser, url: str) -> str:
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
        locale="it-IT"
    )
    page = context.new_page()
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=45000)
        page.wait_for_timeout(3000)  # Attende il rendering JS dei prezzi
        html = page.content()
    finally:
        context.close()
    return html

def run_scraper():
    targets_file = BASE_DIR / "config" / "targets.json"
    if not targets_file.exists():
        print(f"File non trovato: {targets_file}")
        return

    targets_data = json.loads(targets_file.read_text(encoding="utf-8"))
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        for continente, providers in targets_data.items():
            if not providers:
                continue

            print(f"\n--- Avvio scraping continente: {continente.upper()} ---")
            output_continente = {
                "continente": continente,
                "ultimo_aggiornamento": timestamp,
                "totale_provider": 0,
                "provider": []
            }

            for target in providers:
                parser_name = target.get("parser")
                provider_name = target.get("nome", parser_name)
                url = target.get("url_piani")

                try:
                    # Importa dinamicamente src/parsers/<continente>/<parser_name>.py
                    module_path = f"parsers.{continente}.{parser_name}"
                    module = importlib.import_module(module_path)
                    parse_func = getattr(module, f"parse_{parser_name}")

                    print(f"Scaricamento {provider_name} da {url}...")
                    html = fetch_rendered_html(browser, url)

                    piani_estratti = parse_func(html, target)
                    output_continente["provider"].append({
                        "id": target.get("id"),
                        "nome": provider_name,
                        "url_piani": url,
                        "piani": piani_estratti
                    })
                    print(f"[OK] {provider_name}: estratti {len(piani_estratti)} piani.")

                except ModuleNotFoundError:
                    print(f"[SKIP] Parser mancante: src/parsers/{continente}/{parser_name}.py")
                except Exception as e:
                    print(f"[ERRORE] {provider_name}: {e}")

            output_continente["totale_provider"] = len(output_continente["provider"])
            out_file = BASE_DIR / "data" / f"{continente}.json"
            out_file.parent.mkdir(parents=True, exist_ok=True)
            out_file.write_text(json.dumps(output_continente, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"Salvato {out_file}")

        browser.close()

if __name__ == "__main__":
    run_scraper()

