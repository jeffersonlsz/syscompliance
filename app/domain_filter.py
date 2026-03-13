"""
Domain Filter Module

Filters out domains that should not be considered for blocking
(e.g., government, educational, and institutional domains).
"""

# List of specific domains to ignore
IGNORED_DOMAINS = [
    "anatel.gov.br",
    "gov.br",
]

# List of TLD patterns to ignore
IGNORED_PATTERNS = [
    ".gov",
    ".gov.br",
    ".mil",
    ".edu",
    ".edu.br",
    ".jus.br",
]


def is_domain_ignored(domain: str) -> bool:
    """
    Check if a domain should be ignored.

    Args:
        domain: The domain name to check.

    Returns:
        True if the domain should be ignored, False otherwise.
    """
    domain_lower = domain.lower()

    # Check exact matches in ignored list
    for ignored in IGNORED_DOMAINS:
        if domain_lower == ignored or domain_lower.endswith(f".{ignored}"):
            return True

    # Check TLD patterns
    for pattern in IGNORED_PATTERNS:
        if domain_lower.endswith(pattern):
            return True

    return False


def filter_domains(domains: list[str]) -> list[str]:
    """
    Filter out ignored domains from a list.

    Args:
        domains: List of domain names to filter.

    Returns:
        List of domains with ignored ones removed.
    """
    return [domain for domain in domains if not is_domain_ignored(domain)]


def filter_domains_with_source(
    domains_with_source: list[dict]
) -> list[dict]:
    """
    Filter out ignored domains from a list of dicts with source info.

    Args:
        domains_with_source: List of dicts with 'domain' and 'source' keys.

    Returns:
        List of dicts with ignored domains removed.
    """
    return [
        item for item in domains_with_source
        if not is_domain_ignored(item["domain"])
    ]
