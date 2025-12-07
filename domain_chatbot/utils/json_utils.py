"""
JSON extraction utilities for LLM responses.

Provides robust JSON extraction from messy LLM output that may include
markdown code blocks, extra text, or malformed JSON.
"""
import json
import re
from typing import Any, Dict, Optional, Tuple


def extract_json(content: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """
    Extract JSON object from LLM response text.
    
    Handles:
    - JSON in markdown code blocks (```json ... ```)
    - Raw JSON with surrounding text
    - Nested JSON objects with balanced braces
    
    Args:
        content: Raw LLM response text
        
    Returns:
        Tuple of (parsed_json, error_message)
        - On success: (dict, None)
        - On failure: (None, error_string)
    """
    if not content:
        return None, "Empty content"
    
    content = content.strip()
    
    # Try 1: Extract from markdown code blocks
    code_block_match = re.search(r'```(?:json)?\s*(\{[\s\S]*?\})\s*```', content)
    if code_block_match:
        try:
            return json.loads(code_block_match.group(1)), None
        except json.JSONDecodeError:
            pass  # Fall through to other methods
    
    # Try 2: Find balanced braces (handles nested JSON)
    start = content.find('{')
    if start != -1:
        depth = 0
        for i, char in enumerate(content[start:], start):
            if char == '{':
                depth += 1
            elif char == '}':
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(content[start:i + 1]), None
                    except json.JSONDecodeError as e:
                        return None, f"Invalid JSON: {e}"
    
    # Try 3: Simple regex for JSON object (fallback)
    try:
        match = re.search(r'\{.*\}', content, re.DOTALL)
        if match:
            return json.loads(match.group(0)), None
    except json.JSONDecodeError:
        pass
    
    return None, "No JSON found in response"


def extract_json_simple(text: str) -> Optional[Dict[str, Any]]:
    """
    Simple JSON extraction that returns None on failure.
    
    Use this when you don't need error details.
    
    Args:
        text: Raw text potentially containing JSON
        
    Returns:
        Parsed JSON dict or None
    """
    result, _ = extract_json(text)
    return result
