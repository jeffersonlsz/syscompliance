"""
Domain Normalizer Module

Normalizes domain names by removing protocols, paths, ports, and www prefixes.
Uses urllib.parse for reliable URL parsing.
"""

from urllib.parse import urlparse


def normalize_domain(domain: str) -> str:
    """
    Normalize a domain by removing protocol, www prefix, path, query, and port.

    Examples:
        https://site.com/player → site.com
        http://www.site.com → site.com
        site.com:8080 → site.com
        site.com/login → site.com

    Args:
        domain: The raw domain string (may include http://, https://, path, etc.)

    Returns:
        A normalized domain name (e.g., "example.com")
    """
    # Add protocol if missing so urlparse can parse it correctly
    if not domain.startswith(('http://', 'https://')):
        domain = 'http://' + domain

    parsed = urlparse(domain)
    host = parsed.hostname or parsed.netloc

    if host:
        # Remove www. prefix if present
        if host.startswith('www.'):
            host = host[4:]
        return host.lower()

    return domain.lower()


def normalize_domains(domains: list[str]) -> list[str]:
    """
    Normalize a list of domains and remove duplicates.

    Args:
        domains: List of raw domain strings.

    Returns:
        List of unique, normalized domain names (sorted alphabetically).
    """
    normalized = set()
    for domain in domains:
        norm = normalize_domain(domain)
        if norm:
            normalized.add(norm)
    return sorted(normalized)


def normalize_domains_with_source(
    domains_with_source: list[dict]
) -> list[dict]:
    """
    Normalize domains while preserving source information.

    Args:
        domains_with_source: List of dicts with 'domain' and 'source' keys.

    Returns:
        List of dicts with normalized domains and preserved source info.
    """
    seen = set()
    result = []

    for item in domains_with_source:
        norm_domain = normalize_domain(item['domain'])
        key = (norm_domain, item['source'])

        if key not in seen:
            seen.add(key)
            result.append({
                'domain': norm_domain,
                'source': item['source']
            })

    return sorted(result, key=lambda x: x['domain'])
