"""
Ollama LLM client utilities.

Provides a simple interface for querying Ollama models with JSON output.
"""
import ollama
from typing import Any, Dict, Optional

from domain_chatbot.utils.json_utils import extract_json_simple


DEFAULT_MODEL = "llama3"


def query_llama_json(
    system_prompt: str,
    user_text: str,
    model: str = DEFAULT_MODEL
) -> Optional[Dict[str, Any]]:
    """
    Query Ollama model and extract JSON from response.
    
    Args:
        system_prompt: System instructions for the model
        user_text: User's input text
        model: Ollama model to use (default: llama3)
        
    Returns:
        Parsed JSON dict or None on failure
    """
    try:
        response = ollama.chat(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_text},
            ]
        )
        content = response["message"]["content"]
        return extract_json_simple(content)
    except Exception:
        return None
