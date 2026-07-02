from django.template.loader import render_to_string
from weasyprint import HTML


def generate_pdf_report(audit):
    """
    Renders the pdf_report.html template with the audit's data and
    converts it to PDF bytes using WeasyPrint.
    """
    html_string = render_to_string("audits/pdf_report.html", {"audit": audit})
    pdf_bytes = HTML(string=html_string).write_pdf()
    return pdf_bytes