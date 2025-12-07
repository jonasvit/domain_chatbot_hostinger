"""
Utility modules for the domain chatbot.

Exports commonly used functions for convenience.
"""
from domain_chatbot.utils.config import (
    load_config,
    get_supported_tlds,
    get_taken_domains,
)
from domain_chatbot.utils.json_utils import (
    extract_json,
    extract_json_simple,
)
from domain_chatbot.utils.domain_utils import (
    is_valid_domain,
    extract_tld,
    extract_domain_from_text,
    normalize_domain,
)
from domain_chatbot.utils.ollama_client import query_llama_json
