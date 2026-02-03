"""
Step 03: Detect Anomalies (Gemini prompt-driven)

Input:
- anomaly_df (pandas DataFrame)

Output:
- detection_df (CSV-ready DataFrame)
  Columns: row_id, is_anomaly, severity, reason
"""

from typing import Dict, Any
import json
import pandas as pd

from langchain_core.prompts import ChatPromptTemplate
from src.utils.io_utils import df_preview
from src.utils.llm_factory import get_llm


EXPECTED_COLS = ["row_id", "is_anomaly", "severity", "reason"]


def _extract_text_from_gemini(raw) -> str:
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
        text = ""
        for item in raw:
            if isinstance(item, dict) and "text" in item:
                text += item["text"]
        return text.strip()

    if isinstance(raw, dict) and "text" in raw:
        return raw["text"].strip()

    return ""


def _extract_first_json_array(text: str) -> str:
    """
    Extract the FIRST complete JSON array from text.
    Ignores any extra prose before or after.
    """
    stack = []
    start = end = None

    for i, ch in enumerate(text):
        if ch == "[":
            if start is None:
                start = i
            stack.append(ch)
        elif ch == "]" and stack:
            stack.pop()
            if not stack:
                end = i
                break

    if start is None or end is None:
        raise ValueError("No JSON array found")

    return text[start:end + 1]


def _normalize_verdicts(verdicts) -> list:
    """
    Gemini may return:
    - list[dict]
    - list[str(JSON)]
    Normalize to list[dict].
    """
    normalized = []

    for i, item in enumerate(verdicts):
        if isinstance(item, dict):
            normalized.append(item)

        elif isinstance(item, str):
            parsed = json.loads(item)
            if not isinstance(parsed, dict):
                raise ValueError(f"Item {i} is not a JSON object")
            normalized.append(parsed)

        else:
            raise ValueError(f"Unsupported item type at index {i}: {type(item)}")

    return normalized


def run_step(state: Dict[str, Any]) -> Dict[str, Any]:
    cfg = state["config"]
    prompt_text = state["prompts"]["anomaly_detection"]
    anomaly_df: pd.DataFrame = state["anomaly_df"]

    llm = get_llm(
        model=state["env"]["GEMINI_MODEL"],
        temperature=0.2
    )

    # Add row_id
    df = anomaly_df.copy()
    df["row_id"] = range(len(df))

    max_rows = int(cfg["llm"]["max_rows_to_review"])
    preview_df = df.head(max_rows)

    # ---- PROMPT ----
    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "You are an anomaly detection agent. "
            "Analyze transactions and return ONLY a JSON array of decisions."
        ),
        (
            "user",
            """{prompt_text}

        DATASET_CSV_PREVIEW (first {max_rows} rows):
        {preview}
        """
        )
    ])

    msg = prompt.format_messages(
        prompt_text=prompt_text,
        max_rows=max_rows,
        preview=df_preview(preview_df, n=max_rows),
    )

    raw = llm.invoke(msg).content

    try:
        # ---------- STEP 1: Normalize Gemini output ----------
        text = _extract_text_from_gemini(raw)
        if not text:
            raise ValueError("Empty response from LLM")

        # ---------- STEP 2: Extract JSON ----------
        json_text = _extract_first_json_array(text)

        # ---------- STEP 3: Parse ----------
        verdicts = json.loads(json_text)
        if not isinstance(verdicts, list):
            raise ValueError("Parsed JSON is not a list")

        # ---------- STEP 4: Normalize Gemini quirks ----------
        normalized = _normalize_verdicts(verdicts)

        # ---------- STEP 5: DataFrame ----------
        detection_df = pd.json_normalize(normalized)

        # ---------- STEP 6: Enforce CSV schema ----------
        for col in EXPECTED_COLS:
            if col not in detection_df.columns:
                detection_df[col] = ""

        detection_df = detection_df[EXPECTED_COLS]

        # ---------- STEP 7: CSV-safe coercion ----------
        detection_df["row_id"] = (
            pd.to_numeric(detection_df["row_id"], errors="coerce")
            .fillna(-1)
            .astype(int)
        )

        detection_df["is_anomaly"] = (
            detection_df["is_anomaly"]
            .astype(str)
            .str.lower()
            .map({"true": True, "false": False})
            .fillna(False)
        )

        detection_df["severity"] = (
            detection_df["severity"]
            .astype(str)
            .str.lower()
            .where(lambda x: x.isin(["low", "medium", "high"]), "low")
        )

        detection_df["reason"] = detection_df["reason"].astype(str)

        status = "ok"

    except Exception as e:
        state["errors"].append(f"Step03 JSON parse failed: {e}")

        detection_df = pd.DataFrame([{
            "row_id": -1,
            "is_anomaly": False,
            "severity": "error",
            "reason": f"LLM_PARSE_ERROR: {str(e)}"
        }])

        status = "needs_fix"

    state["detection_df"] = detection_df
    state["steps"]["step03_detect_anomalies"] = {"status": status}
    return state
