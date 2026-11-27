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
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True)

    # Configurazione di base per i piani ServerPlan (Starterkit, Startup, Enterprise, Enterprise Plus)
    # Per il codice di estrazione completo e dettagliato, consultare il file di implementazione.
    piani_config = [...]
    # ...
