
import os
import json

from pathlib import Path
from functools import lru_cache

from dotenv import load_dotenv
from langchain_groq import ChatGroq


BASE_DIR = Path(__file__).resolve().parents[3]

load_dotenv(BASE_DIR / ".env")


@lru_cache(maxsize=1)
def get_llm():

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing.")

    return ChatGroq(
        model=os.getenv(
            "LLM_MODEL",
            "openai/gpt-oss-20b"
        ),
        api_key=api_key,
        temperature=float(
            os.getenv("LLM_TEMPERATURE", "0")
        ),
        timeout=60,
        max_retries=2
    )


def generate_structured_output(prompt, schema):

    llm = get_llm()

    planner = llm.with_structured_output(
        schema,
        method="json_mode"
    )

    instruction = (
        "Return only a valid JSON object matching "
        "the following schema:\n"
        + json.dumps(schema.model_json_schema())
        + "\n\n"
        + prompt
    )

    result = planner.invoke(instruction)

    if result is None:
        raise ValueError("No valid operation plan returned.")

    return schema.model_validate(result)
