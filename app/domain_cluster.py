"""
Domain Cluster Module

Identifies related domains using text similarity analysis.
Groups domains that appear to be part of the same network/service.
"""

import difflib
from collections import defaultdict
from typing import List, Dict


# Similarity threshold for grouping domains (0.0 to 1.0)
SIMILARITY_THRESHOLD = 0.6


def extract_domain_parts(domain: str) -> dict:
    """
    Extract parts of a domain for comparison.

    Args:
        domain: Full domain name (e.g., "api.site.com")

    Returns:
        Dict with root, tld, and full parts
    """
    parts = domain.split('.')

    if len(parts) >= 2:
        tld = '.'.join(parts[-2:])
        root = parts[-2]
        subdomain = '.'.join(parts[:-2]) if len(parts) > 2 else ''
    else:
        tld = domain
        root = domain
        subdomain = ''

    return {
        'root': root,
        'tld': tld,
        'subdomain': subdomain,
        'full': domain
    }


def calculate_similarity(domain1: str, domain2: str) -> float:
    """
    Calculate text similarity between two domains.

    Uses SequenceMatcher for string comparison.

    Args:
        domain1: First domain name
        domain2: Second domain name

    Returns:
        Similarity ratio between 0.0 and 1.0
    """
    # Remove TLD for comparison to focus on the name
    parts1 = extract_domain_parts(domain1)
    parts2 = extract_domain_parts(domain2)

    # Compare root names
    root_similarity = difflib.SequenceMatcher(
        None,
        parts1['root'].lower(),
        parts2['root'].lower()
    ).ratio()

    # Compare full domains (without TLD)
    name1 = parts1['root'] + ('.' + parts1['subdomain'] if parts1['subdomain'] else '')
    name2 = parts2['root'] + ('.' + parts2['subdomain'] if parts2['subdomain'] else '')

    full_similarity = difflib.SequenceMatcher(
        None,
        name1.lower(),
        name2.lower()
    ).ratio()

    # Weight root similarity higher
    return (root_similarity * 0.7) + (full_similarity * 0.3)


def find_similar_domains(domains: List[str], threshold: float = SIMILARITY_THRESHOLD) -> Dict[str, List[str]]:
    """
    Find groups of similar domains.

    Args:
        domains: List of domain names
        threshold: Minimum similarity ratio for grouping

    Returns:
        Dict mapping representative domain to list of similar domains
    """
    if not domains:
        return {}

    # Group by TLD first for efficiency
    by_tld = defaultdict(list)
    for domain in domains:
        parts = extract_domain_parts(domain)
        by_tld[parts['tld']].append(domain)

    groups = {}
    used = set()

    for tld, tld_domains in by_tld.items():
        for i, domain1 in enumerate(tld_domains):
            if domain1 in used:
                continue

            similar = [domain1]
            for j, domain2 in enumerate(tld_domains[i + 1:], i + 1):
                if domain2 in used:
                    continue

                similarity = calculate_similarity(domain1, domain2)
                if similarity >= threshold:
                    similar.append(domain2)
                    used.add(domain2)

            if len(similar) > 1:
                groups[domain1] = sorted(similar)
                used.add(domain1)

    return groups


def cluster_domains(domains: List[str]) -> List[Dict]:
    """
    Cluster domains into related groups.

    Args:
        domains: List of domain names

    Returns:
        List of cluster dicts with 'representative', 'members', and 'count'
    """
    similar_groups = find_similar_domains(domains)

    clusters = []
    used = set()

    for representative, members in similar_groups.items():
        if representative not in used:
            clusters.append({
                'representative': representative,
                'members': members,
                'count': len(members)
            })
            used.update(members)

    # Sort by cluster size (largest first)
    clusters.sort(key=lambda x: x['count'], reverse=True)

    return clusters


def generate_subdomain_variations(domain: str) -> List[str]:
    """
    Generate common subdomain variations for a domain.

    Args:
        domain: Root domain name

    Returns:
        List of subdomain variations
    """
    common_subdomains = [
        'www',
        'api',
        'cdn',
        'static',
        'media',
        'assets',
        'app',
        'web',
        'mobile',
        'stream',
        'player',
        'video',
        'live',
        'streaming'
    ]

    variations = [domain]  # Always include the root

    for sub in common_subdomains:
        variations.append(f"{sub}.{domain}")

    return variations


def is_subdomain(domain: str) -> bool:
    """
    Check if a domain is a subdomain (has more than 2 parts).

    Args:
        domain: Domain name to check

    Returns:
        True if subdomain, False if root domain
    """
    # Handle common multi-part TLDs
    multi_part_tlds = ['.com.br', '.gov.br', '.edu.br', '.co.uk', '.org.br']

    for tld in multi_part_tlds:
        if domain.endswith(tld):
            parts_count = domain[:-len(tld)].count('.') + 1
            return parts_count > 1

    # Standard TLDs
    parts = domain.split('.')
    return len(parts) > 2


def get_domain_type(domain: str) -> str:
    """
    Get the type of domain (root or subdomain).

    Args:
        domain: Domain name

    Returns:
        'root' or 'subdomain'
    """
    if is_subdomain(domain):
        return 'subdomain'
    return 'root'


def get_root_domain(domain: str) -> str:
    """
    Extract the root domain from a full domain name.

    Args:
        domain: Full domain name (may include subdomains)

    Returns:
        Root domain (e.g., "example.com" from "api.example.com")
    """
    multi_part_tlds = ['.com.br', '.gov.br', '.edu.br', '.co.uk', '.org.br', '.jus.br']

    for tld in multi_part_tlds:
        if domain.endswith(tld):
            domain_without_tld = domain[:-len(tld)]
            parts = domain_without_tld.split('.')
            if len(parts) >= 1:
                return parts[-1] + tld

    # Standard TLDs
    parts = domain.split('.')
    if len(parts) >= 2:
        return '.'.join(parts[-2:])

    return domain
