"""
Report Generator Module

Generates technical PDF reports with analysis results.
Uses fpdf for PDF creation.
"""

from datetime import datetime
from typing import List, Dict, Optional
from io import BytesIO

from fpdf import FPDF


class ReportPDF(FPDF):
    """Custom PDF class with header and footer."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.report_title = ""

    def set_report_title(self, title: str):
        self.report_title = title

    def header(self):
        # Header background
        self.set_fill_color(102, 126, 234)
        self.rect(0, 0, 210, 25, 'F')

        # Title
        self.set_font('Arial', 'B', 14)
        self.set_text_color(255, 255, 255)
        self.cell(0, 10, self.report_title, 0, 1, 'C')

        # Reset position
        self.ln(15)

    def footer(self):
        # Position at 1.5 cm from bottom
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.set_text_color(128, 128, 128)
        # Page number
        self.cell(0, 10, f'Página {self.page_no()}', 0, 0, 'C')


def generate_report(
    domains: List[Dict],
    files_processed: int,
    domains_ignored: int = 0,
    clusters: Optional[List[Dict]] = None,
    output_path: Optional[str] = None
) -> bytes:
    """
    Generate a technical PDF report.

    Args:
        domains: List of domain dicts with 'domain', 'ip', 'type', 'source'
        files_processed: Number of PDF files analyzed
        domains_ignored: Number of domains filtered out
        clusters: List of domain clusters (related domains)
        output_path: Optional path to save the PDF

    Returns:
        PDF content as bytes
    """
    pdf = ReportPDF()
    pdf.set_report_title("Relatório Técnico de Bloqueio")
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Report metadata
    pdf.set_font('Arial', 'B', 12)
    pdf.set_text_color(51, 51, 51)
    pdf.cell(0, 10, "Informações da Análise", 0, 1)

    pdf.set_font('Arial', '', 10)
    pdf.set_text_color(80, 80, 80)

    analysis_date = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    pdf.cell(0, 6, f"Data da análise: {analysis_date}", 0, 1)
    pdf.cell(0, 6, f"Documentos analisados: {files_processed}", 0, 1)
    pdf.cell(0, 6, f"Domínios detectados: {len(domains)}", 0, 1)
    pdf.cell(0, 6, f"Domínios ignorados (gov/edu/mil): {domains_ignored}", 0, 1)
    pdf.ln(5)

    # Summary statistics
    root_count = sum(1 for d in domains if d.get('type') == 'root')
    subdomain_count = sum(1 for d in domains if d.get('type') == 'subdomain')

    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, "Estatísticas", 0, 1)

    pdf.set_font('Arial', '', 10)
    pdf.cell(0, 6, f"Domínios raiz: {root_count}", 0, 1)
    pdf.cell(0, 6, f"Subdomínios: {subdomain_count}", 0, 1)
    pdf.ln(5)

    # Domain clusters (related domains)
    if clusters:
        pdf.add_page()
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, "Domínios Relacionados", 0, 1)

        pdf.set_font('Arial', '', 10)
        for i, cluster in enumerate(clusters[:10], 1):  # Limit to 10 clusters
            pdf.set_font('Arial', 'B', 10)
            pdf.cell(0, 6, f"Grupo {i}: {cluster['count']} domínios similares", 0, 1)

            pdf.set_font('Arial', '', 9)
            for member in cluster['members'][:5]:  # Limit members shown
                pdf.cell(5, 5, f"  • {member}", 0, 1)

            if len(cluster['members']) > 5:
                pdf.cell(0, 5, f"  ... e mais {len(cluster['members']) - 5} domínios", 0, 1)

            pdf.ln(2)

    # Domain list with IPs
    pdf.add_page()
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, "Domínios Detectados", 0, 1)

    pdf.set_font('Arial', '', 9)

    # Table header
    pdf.set_fill_color(240, 244, 255)
    pdf.set_font('Arial', 'B', 9)
    pdf.cell(70, 7, "Domínio", 1, 0, 'L', True)
    pdf.cell(45, 7, "IP(s)", 1, 0, 'L', True)
    pdf.cell(30, 7, "Tipo", 1, 0, 'L', True)
    pdf.cell(55, 7, "Origem", 1, 1, 'L', True)

    pdf.set_font('Arial', '', 8)

    # Table rows
    for item in domains:
        domain = item.get('domain', '')
        ip = item.get('ip', '')
        domain_type = item.get('type', 'root')
        source = item.get('source', '')

        # Truncate long values
        domain_display = domain[:34] + '..' if len(domain) > 36 else domain
        ip_display = ip[:20] + '..' if len(ip) > 22 else ip
        source_display = source[:25] + '..' if len(source) > 27 else source

        pdf.cell(70, 6, domain_display, 1)
        pdf.cell(45, 6, ip_display, 1)
        pdf.cell(30, 6, domain_type, 1)
        pdf.cell(55, 6, source_display, 1)
        pdf.ln()

    # Blocking list
    pdf.add_page()
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, "Lista de Bloqueio", 0, 1)

    pdf.set_font('Arial', '', 10)
    pdf.multi_cell(0, 6, "Abaixo está a lista completa de domínios para bloqueio:")
    pdf.ln(3)

    pdf.set_font('Courier', '', 9)
    for item in domains:
        pdf.cell(0, 5, item.get('domain', ''), 0, 1)

    # Footer info
    pdf.ln(10)
    pdf.set_font('Arial', 'I', 8)
    pdf.set_text_color(128, 128, 128)
    pdf.multi_cell(0, 5, "Este relatório foi gerado automaticamente pelo Sistema de Extração de Domínios para Bloqueio Regulatório.")

    # Save or return
    if output_path:
        pdf.output(output_path)

    return pdf.output(dest='S').encode('latin-1')


def generate_report_bytes(
    domains: List[Dict],
    files_processed: int,
    domains_ignored: int = 0,
    clusters: Optional[List[Dict]] = None
) -> bytes:
    """
    Generate report and return as bytes for download.

    Args:
        domains: List of domain dicts
        files_processed: Number of PDF files analyzed
        domains_ignored: Number of filtered domains
        clusters: List of domain clusters

    Returns:
        PDF content as bytes
    """
    return generate_report(
        domains=domains,
        files_processed=files_processed,
        domains_ignored=domains_ignored,
        clusters=clusters
    )
