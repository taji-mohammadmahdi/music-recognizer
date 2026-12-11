"""Save recognition results as JSON."""

import json
from datetime import datetime, timezone

from src.config import RESULTS_DIR, RESULTS_FILE


def save_results(results: list[dict]):
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "results": results,
    }
    RESULTS_FILE.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return RESULTS_FILE
