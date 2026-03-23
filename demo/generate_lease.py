"""
One-time script to generate demo/sample_lease.pdf.

Run once from the project root:
    python demo/generate_lease.py

The output file (sample_lease.pdf) is committed and should never
be regenerated automatically. Demo data is sacred.
"""

from pathlib import Path
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT


OUTPUT_PATH = Path(__file__).parent / "sample_lease.pdf"


def build_lease():
    doc = SimpleDocTemplate(
        str(OUTPUT_PATH),
        pagesize=LETTER,
        rightMargin=1 * inch,
        leftMargin=1 * inch,
        topMargin=1 * inch,
        bottomMargin=1 * inch,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "Title",
        parent=styles["Heading1"],
        fontSize=14,
        spaceAfter=6,
        alignment=TA_CENTER,
        fontName="Helvetica-Bold",
    )
    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=10,
        spaceAfter=4,
        alignment=TA_CENTER,
        fontName="Helvetica",
    )
    section_style = ParagraphStyle(
        "Section",
        parent=styles["Heading2"],
        fontSize=11,
        spaceBefore=12,
        spaceAfter=4,
        fontName="Helvetica-Bold",
        textColor=colors.HexColor("#1a1a1a"),
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=9,
        spaceAfter=6,
        leading=14,
        alignment=TA_JUSTIFY,
        fontName="Helvetica",
    )
    clause_style = ParagraphStyle(
        "Clause",
        parent=styles["Normal"],
        fontSize=9,
        spaceAfter=4,
        leading=14,
        leftIndent=20,
        fontName="Helvetica",
    )

    story = []

    # ── HEADER ──────────────────────────────────────────────────────────────
    story.append(Paragraph("COMMERCIAL OFFICE LEASE AGREEMENT", title_style))
    story.append(Paragraph("4500 Bee Caves Road, Suite 200, Austin, Texas 78746", subtitle_style))
    story.append(Spacer(1, 4))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cccccc")))
    story.append(Spacer(1, 8))

    # ── PARTIES ─────────────────────────────────────────────────────────────
    story.append(Paragraph("PARTIES", section_style))
    story.append(Paragraph(
        "This Commercial Office Lease Agreement (\"Lease\") is entered into as of December 1, 2025, "
        "by and between <b>Bee Caves Office Partners, LLC</b>, a Texas limited liability company "
        "(\"Landlord\"), and <b>Nexus Analytics LLC</b>, a Delaware limited liability company "
        "(\"Tenant\").",
        body_style,
    ))

    # ── PREMISES ────────────────────────────────────────────────────────────
    story.append(Paragraph("1. PREMISES", section_style))
    story.append(Paragraph(
        "Landlord hereby leases to Tenant, and Tenant hereby leases from Landlord, "
        "Suite 200 consisting of approximately 4,850 rentable square feet located on the "
        "second floor of the building at 4500 Bee Caves Road, Austin, Texas 78746 "
        "(the \"Premises\"), together with the non-exclusive right to use common areas.",
        body_style,
    ))

    # ── TERM ────────────────────────────────────────────────────────────────
    story.append(Paragraph("2. TERM", section_style))
    story.append(Paragraph(
        "The lease term shall commence on January 1, 2026 (\"Commencement Date\") and shall "
        "expire on December 31, 2030, unless sooner terminated pursuant to the terms of this "
        "Lease (\"Term\"). The Term is five (5) years.",
        body_style,
    ))

    # ── BASE RENT ────────────────────────────────────────────────────────────
    story.append(Paragraph("3. BASE RENT", section_style))
    story.append(Paragraph(
        "Tenant shall pay to Landlord base rent at the rate of Thirty-Eight Dollars ($38.00) "
        "per rentable square foot per year, payable in equal monthly installments of "
        "Fifteen Thousand Three Hundred Eighty-Three Dollars and 33/100 ($15,383.33) "
        "on the first day of each calendar month. Base rent shall increase by three percent "
        "(3%) on each anniversary of the Commencement Date.",
        body_style,
    ))

    # ── CAM ──────────────────────────────────────────────────────────────────
    story.append(Paragraph("4. COMMON AREA MAINTENANCE (CAM) CHARGES", section_style))
    story.append(Paragraph(
        "In addition to base rent, Tenant shall pay Tenant's proportionate share of all "
        "operating expenses, taxes, insurance, maintenance, management fees, and capital "
        "expenditures incurred by Landlord in connection with the operation of the building "
        "and the land on which it is situated (collectively, \"CAM Charges\"). CAM Charges "
        "shall be estimated monthly and reconciled annually.",
        body_style,
    ))
    story.append(Paragraph(
        "<b>4.1 No Cap on CAM Charges.</b> Notwithstanding any provision to the contrary, "
        "there shall be no cap or limitation on increases in CAM Charges from year to year. "
        "Tenant acknowledges that CAM Charges may increase without limit based on actual "
        "operating costs incurred by Landlord.",
        clause_style,
    ))

    # ── TI ALLOWANCE ─────────────────────────────────────────────────────────
    story.append(Paragraph("5. TENANT IMPROVEMENT ALLOWANCE", section_style))
    story.append(Paragraph(
        "Landlord shall provide Tenant with a tenant improvement allowance of Fifteen Dollars "
        "($15.00) per rentable square foot (\"TI Allowance\"), totaling Seventy-Two Thousand "
        "Seven Hundred Fifty Dollars ($72,750.00). The TI Allowance shall be disbursed "
        "following Tenant's submission of paid invoices and lien waivers. Any unused portion "
        "of the TI Allowance shall not be credited or refunded to Tenant.",
        body_style,
    ))

    # ── RENEWAL OPTION ───────────────────────────────────────────────────────
    story.append(Paragraph("6. RENEWAL OPTION", section_style))
    story.append(Paragraph(
        "Provided Tenant is not in default, Tenant shall have one (1) option to renew this "
        "Lease for an additional term of three (3) years (\"Renewal Term\") by providing "
        "written notice to Landlord no later than nine (9) months prior to the expiration "
        "of the initial Term.",
        body_style,
    ))
    story.append(Paragraph(
        "<b>6.1 Renewal Rent.</b> The base rent during the Renewal Term shall be at fair "
        "market value as determined solely by Tenant in Tenant's reasonable judgment, based "
        "on comparable transactions in the Austin office market. Landlord shall not dispute "
        "Tenant's determination of fair market value absent manifest error.",
        clause_style,
    ))

    # ── EARLY TERMINATION ────────────────────────────────────────────────────
    story.append(Paragraph("7. EARLY TERMINATION RIGHT", section_style))
    story.append(Paragraph(
        "Tenant shall have the right to terminate this Lease effective as of the last day "
        "of the thirty-sixth (36th) month following the Commencement Date (i.e., "
        "December 31, 2028) by delivering written notice of termination to Landlord no "
        "later than sixty (60) days prior to the effective date of termination "
        "(\"Termination Notice\"). In the event Tenant exercises this termination right, "
        "Tenant shall pay a termination fee equal to two (2) months of then-current base "
        "rent. Landlord shall have no further recourse against Tenant following payment "
        "of the termination fee.",
        body_style,
    ))

    # ── GUARANTEE ────────────────────────────────────────────────────────────
    story.append(Paragraph("8. PERSONAL GUARANTEE", section_style))
    story.append(Paragraph(
        "The obligations of Tenant under this Lease shall be the sole and exclusive "
        "obligations of Nexus Analytics LLC. No personal guarantee of the principals, "
        "members, officers, or employees of Tenant is required or provided in connection "
        "with this Lease. Landlord's sole recourse for any default by Tenant shall be "
        "against the assets of Nexus Analytics LLC.",
        body_style,
    ))

    # ── USE ──────────────────────────────────────────────────────────────────
    story.append(Paragraph("9. USE", section_style))
    story.append(Paragraph(
        "The Premises shall be used solely for general office purposes, including software "
        "development, data analytics, and related business activities, and for no other "
        "purpose without the prior written consent of Landlord.",
        body_style,
    ))

    # ── DEFAULT ──────────────────────────────────────────────────────────────
    story.append(Paragraph("10. DEFAULT AND REMEDIES", section_style))
    story.append(Paragraph(
        "In the event of any monetary default, Landlord shall provide Tenant written notice "
        "and a cure period of fifteen (15) days. For non-monetary defaults, Tenant shall "
        "have thirty (30) days to cure following written notice, or such longer period as "
        "reasonably necessary if the default cannot be cured within thirty (30) days and "
        "Tenant has commenced cure. Upon an uncured default, Landlord may terminate this "
        "Lease and pursue available remedies at law or in equity.",
        body_style,
    ))

    # ── SUBORDINATION ────────────────────────────────────────────────────────
    story.append(Paragraph("11. SUBORDINATION AND ATTORNMENT", section_style))
    story.append(Paragraph(
        "This Lease is and shall be subject and subordinate to any and all mortgages, deeds "
        "of trust, and ground leases now or hereafter encumbering the Premises. Tenant "
        "agrees to execute such instruments as may be reasonably requested by Landlord or "
        "any lender to confirm such subordination. Tenant agrees to attorn to any successor "
        "landlord.",
        body_style,
    ))

    # ── INSURANCE ────────────────────────────────────────────────────────────
    story.append(Paragraph("12. INSURANCE", section_style))
    story.append(Paragraph(
        "Tenant shall maintain, at Tenant's sole cost and expense, commercial general "
        "liability insurance with limits of not less than Two Million Dollars ($2,000,000) "
        "per occurrence and Five Million Dollars ($5,000,000) in the aggregate, naming "
        "Landlord as an additional insured. Tenant shall also maintain property insurance "
        "covering Tenant's personal property and improvements.",
        body_style,
    ))

    # ── SIGNATURES ───────────────────────────────────────────────────────────
    story.append(Spacer(1, 16))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cccccc")))
    story.append(Spacer(1, 8))
    story.append(Paragraph("SIGNATURES", section_style))
    story.append(Paragraph(
        "IN WITNESS WHEREOF, the parties have executed this Lease as of the date first "
        "written above.",
        body_style,
    ))
    story.append(Spacer(1, 20))

    sig_style = ParagraphStyle(
        "Sig",
        parent=styles["Normal"],
        fontSize=9,
        leading=18,
        fontName="Helvetica",
    )
    story.append(Paragraph(
        "<b>LANDLORD:</b><br/>"
        "Bee Caves Office Partners, LLC<br/><br/>"
        "By: _________________________________<br/>"
        "Name: ________________________________<br/>"
        "Title: _________________________________<br/>"
        "Date: __________________________________",
        sig_style,
    ))
    story.append(Spacer(1, 20))
    story.append(Paragraph(
        "<b>TENANT:</b><br/>"
        "Nexus Analytics LLC<br/><br/>"
        "By: _________________________________<br/>"
        "Name: ________________________________<br/>"
        "Title: _________________________________<br/>"
        "Date: __________________________________",
        sig_style,
    ))

    doc.build(story)
    print(f"Created: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_lease()
