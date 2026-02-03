"""
Step 01: Generate Synthetic Data (Gemini prompt-driven, batched)

Input:
- sample_df
- metadata_text
- prompt text

Output:
- synthetic_df (DataFrame)

Behavior:
- Uses env-based config (dev / test / prod)
- Gemini generates small batches (30–50 rows)
- Python loops until target rows are reached
"""

from typing import Dict, Any, List
import json
import pandas as pd

from langchain_core.prompts import ChatPromptTemplate
from src.utils.io_utils import df_preview
from src.utils.llm_factory import get_llm


# ---------- Helpers ----------

def _extract_text(raw) -> str:
    """
    Normalize Gemini output to plain text.
    Gemini may return:
    - str
    - list of {"type": "text", "text": "..."}
    - dict with {"text": "..."}
    """
    if isinstance(raw, str):
        return raw.strip()

    if isinstance(raw, list):
        return "".join(
            item.get("text", "")
            for item in raw
            if isinstance(item, dict)
        ).strip()

    if isinstance(raw, dict):
        return raw.get("text", "").strip()

    return ""


# ---------- Main Step ----------

def run_step(state: Dict[str, Any]) -> Dict[str, Any]:
    cfg = state["config"]

    # -------- ENV SELECTION --------
    # cfg["env"] should be: dev | test | prod
    env_name = cfg.get("env", "dev")

    synthetic_cfg = cfg["synthetic"][env_name]

    target_rows = int(synthetic_cfg["output_rows"])
    batch_size = int(synthetic_cfg["batch_size"])
    max_attempts = int(synthetic_cfg["max_attempts"])

    prompt_text = state["prompts"]["synthetic_generation"]
    sample_df: pd.DataFrame = state["sample_df"]
    metadata_text: str = state.get("metadata_text", "")

    llm = get_llm(
        model=state["env"]["GEMINI_MODEL"],
        temperature=0.3
    )

    # -------- PROMPT --------
    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "You are a Synthetic Data Generator agent. "
            "Each response generates ONE SMALL BATCH of realistic synthetic rows."
        ),
        (
            "user",
            """{prompt_text}

            IMPORTANT:
            - Generate ONLY one batch (around {batch_size} rows)
            - Return ONLY a JSON array
            - No markdown, no explanations

            SAMPLE_CSV_PREVIEW:
            {sample_preview}

            METADATA:
            {metadata_text}
            """
        )
    ])

    msg = prompt.format_messages(
        prompt_text=prompt_text,
        batch_size=batch_size,
        sample_preview=df_preview(sample_df, n=min(50, len(sample_df))),
        metadata_text=metadata_text[:5000],
    )

    # -------- BATCH LOOP --------
    all_rows: List[dict] = []
    attempts = 0

    while len(all_rows) < target_rows and attempts < max_attempts:
        attempts += 1

        raw = llm.invoke(msg).content
        text = _extract_text(raw)

        if not text:
            state["errors"].append(
                f"Step01 empty LLM response (attempt {attempts})"
            )
            continue

        try:
            rows = json.loads(text)
            if not isinstance(rows, list):
                raise ValueError("LLM output is not a list")

            valid_rows = [r for r in rows if isinstance(r, dict)]
            all_rows.extend(valid_rows)

        except Exception as e:
            state["errors"].append(
                f"Step01 JSON parse failed (attempt {attempts}): {e}"
            )
            continue

    # -------- FAILURE FALLBACK --------
    if not all_rows:
        state["errors"].append(
            "Step01 failed: no synthetic data generated"
        )
        state["synthetic_df"] = sample_df.copy()
        state["steps"]["step01_generate_synthetic"] = {
            "status": "fallback_used",
            "env": env_name
        }
        return state

    # -------- FINAL DATAFRAME --------
    synthetic_df = pd.DataFrame(all_rows).head(target_rows)

    state["synthetic_df"] = synthetic_df
    state["steps"]["step01_generate_synthetic"] = {
        "status": "ok",
        "env": env_name,
        "rows": len(synthetic_df),
        "batches_used": attempts
    }

    return state
