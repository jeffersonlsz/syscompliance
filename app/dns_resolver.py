"""
DNS Resolver Module

Resolves domain names to IP addresses using dnspython.
Supports multiple IP records per domain.
Includes timeout handling to avoid hanging on unresponsive domains.
"""

import dns.resolver
import dns.exception


# Configure DNS resolver timeouts
DNS_TIMEOUT = 2  # seconds per query
DNS_LIFETIME = 3  # total lifetime for all retries


def resolve_domain(domain: str) -> str:
    """
    Resolve a domain name to its primary IP address.

    Args:
        domain: The domain name to resolve.

    Returns:
        The first IP address as a string, or an error message if resolution fails.
    """
    resolver = dns.resolver.Resolver()
    resolver.timeout = DNS_TIMEOUT
    resolver.lifetime = DNS_LIFETIME

    try:
        answers = resolver.resolve(domain, 'A')
        for rdata in answers:
            return str(rdata)
        return "No A record found"
    except dns.resolver.NXDOMAIN:
        return "NXDOMAIN (domain does not exist)"
    except dns.resolver.NoAnswer:
        return "No A record found"
    except dns.resolver.NoNameservers:
        return "No nameservers available"
    except dns.exception.Timeout:
        return "DNS timeout"
    except Exception as e:
        return f"Error: {str(e)}"


def resolve_domain_all_ips(domain: str) -> list[str]:
    """
    Resolve a domain name to all its IP addresses.

    Args:
        domain: The domain name to resolve.

    Returns:
        List of all IP addresses, or error message in a list if resolution fails.
    """
    resolver = dns.resolver.Resolver()
    resolver.timeout = DNS_TIMEOUT
    resolver.lifetime = DNS_LIFETIME

    try:
        answers = resolver.resolve(domain, 'A')
        ips = [str(rdata) for rdata in answers]
        return ips if ips else ["No A record found"]
    except dns.resolver.NXDOMAIN:
        return ["NXDOMAIN"]
    except dns.resolver.NoAnswer:
        return ["No A record"]
    except dns.resolver.NoNameservers:
        return ["No nameservers"]
    except dns.exception.Timeout:
        return ["DNS timeout"]
    except Exception as e:
        return [f"Error: {str(e)}"]


def resolve_domains(domains: list[str]) -> list[dict]:
    """
    Resolve a list of domains to their IP addresses.

    Args:
        domains: List of domain names to resolve.

    Returns:
        List of dicts with 'domain' and 'ip' keys (single IP).
    """
    results = []
    for domain in domains:
        ip = resolve_domain(domain)
        results.append({
            "domain": domain,
            "ip": ip
        })
    return results


def resolve_domains_with_source(
    domains_with_source: list[dict]
) -> list[dict]:
    """
    Resolve domains while preserving source information.
    Returns all IPs for each domain.

    Args:
        domains_with_source: List of dicts with 'domain' and 'source' keys.

    Returns:
        List of dicts with 'domain', 'ip' (comma-separated), 'all_ips' (list), and 'source' keys.
    """
    results = []
    for item in domains_with_source:
        all_ips = resolve_domain_all_ips(item['domain'])
        ip_display = ", ".join(all_ips) if all_ips else "No IP found"

        results.append({
            "domain": item['domain'],
            "ip": ip_display,
            "all_ips": all_ips,
            "source": item['source']
        })
    return results


def resolve_domains_multiple_ips(
    domains_with_source: list[dict]
) -> list[dict]:
    """
    Resolve domains and return each IP as a separate entry.

    Args:
        domains_with_source: List of dicts with 'domain' and 'source' keys.

    Returns:
        List of dicts, one per IP address found.
    """
    results = []
    for item in domains_with_source:
        all_ips = resolve_domain_all_ips(item['domain'])

        for ip in all_ips:
            results.append({
                "domain": item['domain'],
                "ip": ip,
                "source": item['source']
            })

    return results
