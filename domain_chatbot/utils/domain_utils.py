"""
Domain name utilities.

Provides validation, extraction, and manipulation functions for domain names.
"""
import re
from typing import Optional


# Pattern for valid domain names: alphanumeric with hyphens, followed by TLD
DOMAIN_PATTERN = re.compile(r'^[a-zA-Z0-9][-a-zA-Z0-9]*\.[a-zA-Z]{2,10}$')
DOMAIN_EXTRACT_PATTERN = re.compile(r'[a-zA-Z0-9][-a-zA-Z0-9]*\.[a-zA-Z]{2,10}')


def is_valid_domain(domain: str) -> bool:
    """
    Check if a string is a valid domain name format.
    
    Args:
        domain: String to validate
        
    Returns:
        True if valid domain format, False otherwise
    """
    if not domain or not isinstance(domain, str):
        return False
    return bool(DOMAIN_PATTERN.match(domain.strip()))


def extract_tld(domain: str) -> str:
    """
    Extract TLD from a domain name.
    
    Args:
        domain: Domain name (e.g., "example.com")
        
    Returns:
        TLD with leading dot (e.g., ".com") or empty string if invalid
    """
    if not domain or "." not in domain:
        return ""
    return "." + domain.split(".")[-1].lower()


def extract_domain_from_text(text: str) -> Optional[str]:
    """
    Extract a domain name from user input text.
    
    Handles common formats:
    - Plain domain: example.com
    - With www: www.example.com
    - Full URL: https://example.com/path
    - With punctuation: "Is example.com available?"
    
    Args:
        text: User input text
        
    Returns:
        Extracted domain in lowercase, or None if not found
    """
    if not text:
        return None
    
    # Remove common URL prefixes
    cleaned = re.sub(r'https?://', '', text)
    cleaned = re.sub(r'www\.', '', cleaned)
    
    # Find domain pattern
    match = DOMAIN_EXTRACT_PATTERN.search(cleaned)
    if match:
        return match.group(0).lower()
    
    return None


def normalize_domain(domain: str) -> str:
    """
    Normalize a domain name to lowercase without protocol/www.
    
    Args:
        domain: Domain name to normalize
        
    Returns:
        Normalized domain string
    """
    if not domain:
        return ""
    
    domain = domain.lower().strip()
    domain = re.sub(r'https?://', '', domain)
    domain = re.sub(r'^www\.', '', domain)
    
    # Remove trailing slashes/paths
    domain = domain.split('/')[0]
    
    return domain
