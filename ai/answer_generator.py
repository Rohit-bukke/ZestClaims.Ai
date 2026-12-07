"""Natural-language answer generator from SQL query results."""

import logging
import re

import pandas as pd

from ai.ollama_client import generate_chat_response
from ai.prompts import ANSWER_SYSTEM_PROMPT, build_answer_user_prompt

logger = logging.getLogger(__name__)


def _format_results_for_llm(df: pd.DataFrame, max_preview_rows: int = 25) -> str:
    """Convert a DataFrame into a compact text table for the LLM."""
    if df.empty:
        return "(0 rows returned)"
    preview = df.head(max_preview_rows)
    text = preview.to_string(index=False)
    if len(df) > max_preview_rows:
        text += f"\n... ({len(df) - max_preview_rows} more rows omitted)"
    return text


def generate_answer(
    question: str,
    sql: str,
    df: pd.DataFrame,
    model: str | None = None,
) -> str:
    """Generate a plain-English explanation of SQL query results."""
    if df.empty:
        return "No matching claims were found for your question."

    results_preview = _format_results_for_llm(df)
    user_prompt = build_answer_user_prompt(question, sql, results_preview)

    logger.debug("Answer Generation Prompt:\n%s", user_prompt)
    raw_answer = generate_chat_response(
        system_prompt=ANSWER_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        temperature=0.2,
        model=model,
    )
    cleaned = re.sub(
        r"<think>.*?</think>", "", raw_answer, flags=re.DOTALL | re.IGNORECASE
    ).strip()
    return cleaned
