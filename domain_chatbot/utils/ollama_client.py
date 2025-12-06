import ollama
import json
import re

def extract_json_from_text(text):
    """
    Robustly extracts a JSON object or array from messy LLM output.
    """
    text = text.strip()
    try:
        # Try standard JSON object
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match: return json.loads(match.group(0))
    except: pass
    
    try:
        # Try standard JSON array
        match = re.search(r'\[.*\]', text, re.DOTALL)
        if match: return json.loads(match.group(0))
    except: pass
    return None

def query_llama_json(system_prompt, user_text, model='llama3'):
    """
    Generic wrapper for Ollama chat that expects JSON output.
    """
    try:
        response = ollama.chat(model=model, messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_text},
        ])
        content = response['message']['content']
        return extract_json_from_text(content)
    except Exception as e:
        # In production, logging would go here
        return None
