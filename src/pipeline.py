"""LangChain linear pipeline builder (Gemini)."""

from langchain_core.runnables import RunnableLambda

from src.steps.step01_generate_synthetic import run_step as step01
from src.steps.step02_inject_anomalies import run_step as step02
from src.steps.step03_detect_anomalies import run_step as step03


def build_pipeline():
    return (
        RunnableLambda(step01)
        | RunnableLambda(step02)
        | RunnableLambda(step03)
    )
