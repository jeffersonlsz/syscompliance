"""
Main FastAPI Application

Sistema de Extração de Domínios para Bloqueio Regulatório.
Supports batch processing, subdomain detection, domain clustering, and report generation.
"""

import os
import tempfile
from typing import List
from datetime import datetime

from fastapi import FastAPI, Request, File, UploadFile, Form
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.templating import Jinja2Templates

from app.pdf_parser import extract_text_from_pdf_bytes
from app.domain_extractor import extract_domains
from app.domain_normalizer import normalize_domain
from app.domain_filter import filter_domains_with_source, is_domain_ignored
from app.dns_resolver import resolve_domains_with_source
from app.blocking_list_generator import generate_blocking_list_bytes
from app.domain_cluster import (
    generate_subdomain_variations,
    get_domain_type,
    get_root_domain,
    cluster_domains
)
from app.report_generator import generate_report_bytes

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Sistema de Extração de Domínios para Bloqueio Regulatório",
    description="Extrai domínios de PDFs e gera listas de bloqueio",
    version="3.0.0"
)

templates = Jinja2Templates(directory="templates")

# Temporary directory for uploaded files
TEMP_DIR = tempfile.gettempdir()


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Render the home page with PDF upload form."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/process", response_class=HTMLResponse)
async def process_pdf(
    request: Request,
    files: List[UploadFile] = File(...)
):
    """
    Process multiple uploaded PDF files:
    1. Extract text from each PDF
    2. Extract domains from text
    3. Normalize domains
    4. Filter out ignored domains (gov, edu, etc.)
    5. Remove duplicates
    6. Detect subdomains and generate variations
    7. Resolve DNS (all IPs)
    8. Classify domain types
    9. Display results with source document info
    """
    # Validate files
    valid_files = []
    for file in files:
        if not file.filename.endswith('.pdf'):
            return templates.TemplateResponse(
                "index.html",
                {
                    "request": request,
                    "error": f"Arquivo '{file.filename}' não é um PDF. Apenas arquivos PDF são aceitos."
                }
            )
        valid_files.append(file)

    if not valid_files:
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "error": "Nenhum arquivo válido enviado."
            }
        )

    try:
        # Collect all domains with their source document
        all_domains_with_source = []
        total_raw_domains = 0
        ignored_count = 0
        files_list = [file.filename for file in valid_files]

        for file in valid_files:
            # Read file content
            content = await file.read()

            # Extract text from PDF bytes
            text = extract_text_from_pdf_bytes(content)

            # Extract domains from text
            raw_domains = extract_domains(text)
            total_raw_domains += len(raw_domains)

            # Normalize and add source info
            for domain in raw_domains:
                normalized = normalize_domain(domain)

                # Check if should be ignored
                if is_domain_ignored(normalized):
                    ignored_count += 1
                    continue

                all_domains_with_source.append({
                    "domain": normalized,
                    "source": file.filename
                })

        # Remove duplicates (keep first occurrence with source)
        seen = set()
        unique_domains = []
        for item in all_domains_with_source:
            key = item["domain"]
            if key not in seen:
                seen.add(key)
                unique_domains.append(item)

        # Sort by domain name
        unique_domains.sort(key=lambda x: x["domain"])

        # Resolve DNS for each domain (all IPs)
        domain_results = resolve_domains_with_source(unique_domains)

        # Add domain type classification
        for item in domain_results:
            item["type"] = get_domain_type(item["domain"])
            item["root_domain"] = get_root_domain(item["domain"])

        # Find related domain clusters
        domain_names = [item["domain"] for item in domain_results]
        clusters = cluster_domains(domain_names)

        # Calculate statistics
        root_count = sum(1 for item in domain_results if item["type"] == "root")
        subdomain_count = sum(1 for item in domain_results if item["type"] == "subdomain")

        return templates.TemplateResponse(
            "result.html",
            {
                "request": request,
                "domains": domain_results,
                "clusters": clusters,
                "total_found": len(domain_results),
                "total_raw": total_raw_domains,
                "files_processed": len(valid_files),
                "files_list": files_list,
                "domains_ignored": ignored_count,
                "root_count": root_count,
                "subdomain_count": subdomain_count,
                "analysis_date": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            }
        )

    except Exception as e:
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "error": f"Erro ao processar PDFs: {str(e)}"
            }
        )


@app.post("/download-blocking-list")
async def download_blocking_list(domains: str = Form(...)):
    """
    Generate and download blocking list file.

    Args:
        domains: Comma-separated list of domains to include in the blocking list.
    """
    domain_list = [d.strip() for d in domains.split(',') if d.strip()]
    content = generate_blocking_list_bytes(domain_list)

    return StreamingResponse(
        iter([content]),
        media_type="text/plain",
        headers={
            "Content-Disposition": "attachment; filename=lista_bloqueio.txt"
        }
    )


@app.post("/download-report")
async def download_report(
    domains: str = Form(...),
    files_processed: int = Form(...),
    domains_ignored: int = Form(...)
):
    """
    Generate and download technical PDF report.

    Args:
        domains: JSON-like string with domain data
        files_processed: Number of PDF files analyzed
        domains_ignored: Number of filtered domains
    """
    import json
    
    # Parse domains from form data
    try:
        logger.info("Parsing domains for report generation")
        domain_list = json.loads(domains)
    except:
        # Fallback: parse comma-separated domains
        domain_list = [
            {"domain": d.strip(), "ip": "", "type": "root", "source": ""}
            for d in domains.split(',') if d.strip()
        ]

    # Generate clusters
    domain_names = [d.get("domain", "") if isinstance(d, dict) else d for d in domain_list]
    clusters = cluster_domains(domain_names)

    # Generate report
    content = generate_report_bytes(
        domains=domain_list,
        files_processed=files_processed,
        domains_ignored=domains_ignored,
        clusters=clusters
    )

    return StreamingResponse(
        iter([content]),
        media_type="application/pdf",
        headers={
            "Content-Disposition": "attachment; filename=relatorio_tecnico.pdf"
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
