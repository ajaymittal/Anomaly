"""Step 02: Inject 80% Anomaly Transactions (Gemini prompt-driven)

Input:
- synthetic_df

Output:
- anomaly_df (DataFrame)
"""

from typing import Dict, Any
import pandas as pd
import json

from langchain_core.prompts import ChatPromptTemplate

from src.utils.io_utils import df_preview
from src.utils.llm_factory import get_llm


def run_step(state: Dict[str, Any]) -> Dict[str, Any]:
    cfg = state["config"]
    prompt_text = state["prompts"]["anomaly_injection"]
    synthetic_df: pd.DataFrame = state["synthetic_df"]

    llm = get_llm(model=state["env"]["GEMINI_MODEL"], temperature=0.3)

    prompt = ChatPromptTemplate.from_messages([
        ("system", "you are a Synthetic Data Generator agent, based on the provided description and configuration"),
        ("user",
         """{prompt_text}

        SYNTHETIC_CSV_PREVIEW:
        {synthetic_preview}

        TARGET:
        Make ~{target_ratio} of transactions anomalous.
        """)
            ])

    msg = prompt.format_messages(
        prompt_text=prompt_text,
        synthetic_preview=df_preview(synthetic_df, n=30),
        target_ratio=cfg["anomaly"]["target_anomaly_ratio"],
    )

    raw = llm.invoke(msg).content

    try:
        rows = json.loads(raw)
        if not isinstance(rows, list):
            raise ValueError("LLM output is not a list")
        anomaly_df = pd.DataFrame(rows)
    except Exception as e:
        state["errors"].append(f"Step02 JSON parse failed: {e}")
        anomaly_df = synthetic_df.copy()
        state["steps"]["step02_inject_anomalies"] = {"status": "fallback_used"}
        state["anomaly_df"] = anomaly_df
        return state

    state["anomaly_df"] = anomaly_df
    state["steps"]["step02_inject_anomalies"] = {"status": "ok", "rows": len(anomaly_df)}
    return state
