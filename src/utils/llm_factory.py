import os
from langchain_google_genai import ChatGoogleGenerativeAI


def get_llm(model: str = None, temperature: float = 0.0):
    """
    Always returns a valid Gemini LLM instance or fails fast with
    a clear error message.
    """

    # 1. Resolve model name safely
    model_name = (
        model
        or os.getenv("GEMINI_MODEL")
        or "gemini-1.5-flash"
    )

    if not isinstance(model_name, str) or not model_name.strip():
        raise RuntimeError(
            f"Invalid Gemini model name resolved: {model_name!r}"
        )

    # 2. Resolve API key safely
    api_key = os.getenv("GEMINI_KEY")
    print(api_key)

    if not api_key:
        raise RuntimeError(
            "GOOGLE_API_KEY not found. "
            "Set it in .env or as an environment variable."
        )

    # 3. Create LLM
    return ChatGoogleGenerativeAI(
        model=model_name,
        temperature=temperature,
        api_key=api_key,
    )
