"""
Domain Extractor Module

Identifies and extracts domain names from text using regex patterns.
Handles various formats:
- Simple domains: example.com
- Full URLs: https://www.example.com/path
- Domains with ports: example.com:8080
- Domains with paths: example.com/login
"""

import re

# Regex pattern for detecting domains in various formats
# Matches:
# - example.com
# - www.example.com
# - https://example.com
# - https://www.example.com/path/to/page
# - example.com:8080
# - example.com/login
DOMAIN_PATTERN = re.compile(
    r'\b(?:https?://)?'  # Optional protocol (http:// or https://)
    r'(?:www\.)?'  # Optional www prefix
    r'('  # Start capture group for domain
    r'[a-zA-Z0-9]'  # First character must be alphanumeric
    r'(?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?'  # Label body (max 63 chars)
    r'(?:'  # Additional subdomains/labels
    r'\.[a-zA-Z0-9]'  # Dot followed by alphanumeric
    r'(?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?'  # Label body
    r')*'  # Zero or more additional labels
    r'\.[a-zA-Z]{2,}'  # TLD (at least 2 characters)
    r')'  # End capture group for domain
    r'(?::\d+)?'  # Optional port (:8080)
    r'(?:/[^\s]*)?'  # Optional path
    r'\b',
    re.IGNORECASE
)


def extract_domains(text: str) -> list[str]:
    """
    Extract all domain names from the given text.

    Args:
        text: The text content to search for domains.

    Returns:
        A list of domain strings found in the text (may include protocol, path, etc.)
    """
    matches = DOMAIN_PATTERN.findall(text)
    return matches


def extract_domains_from_text(text: str) -> list[str]:
    """
    Extract raw domain matches from text.
    This is an alias for extract_domains for clarity.

    Args:
        text: The text content to search for domains.

    Returns:
        A list of raw domain strings.
    """
    return extract_domains(text)
