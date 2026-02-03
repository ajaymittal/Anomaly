import os
import json
from datetime import datetime
from typing import Dict, Any

def build_report(
    out_dir: str,
    steps: Dict[str, Any],
    llm_usage: Dict[str, Any],
    metrics: Dict[str, Any],
    errors: list,
) -> str:
    os.makedirs(out_dir, exist_ok=True)

    report = {
        "generated_at_utc": datetime.utcnow().isoformat() + "Z",
        "status": "success" if not errors else "partial_success",
        "steps": steps,
        "llm_validation": llm_usage,
        "metrics": metrics,
        "errors": errors,
    }

    report_path = os.path.join(out_dir, "execution_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    return report_path
