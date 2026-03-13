"""
Blocking List Generator Module

Generates blocking list files (.txt) with domains ready for network blocking.
"""

import io


def generate_blocking_list(domains: list[str]) -> str:
    """
    Generate a blocking list as a text string.

    Args:
        domains: List of domain names to include in the blocking list.

    Returns:
        A string containing the blocking list (one domain per line).
    """
    return "\n".join(domains)


def generate_blocking_list_bytes(domains: list[str]) -> bytes:
    """
    Generate a blocking list as bytes (for file download).

    Args:
        domains: List of domain names to include in the blocking list.

    Returns:
        Bytes content of the blocking list file.
    """
    content = generate_blocking_list(domains)
    return content.encode('utf-8')


def create_blocking_list_file(domains: list[str], output_path: str) -> None:
    """
    Create a blocking list file on disk.

    Args:
        domains: List of domain names to include.
        output_path: Path where the file will be saved.
    """
    content = generate_blocking_list(domains)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
