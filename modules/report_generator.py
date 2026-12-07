
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet


def generate_pdf_report(df):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4
    )

    styles = getSampleStyleSheet()
    content = []

    content.append(
        Paragraph("DataLab AI - Dataset Report", styles["Title"])
    )
    content.append(Spacer(1, 20))

    summary = [
        ["Metric", "Value"],
        ["Total Rows", f"{len(df):,}"],
        ["Total Columns", str(df.shape[1])],
        ["Missing Values", f"{df.isnull().sum().sum():,}"],
        ["Duplicate Rows", f"{df.duplicated().sum():,}"]
    ]

    summary_table = Table(summary)

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#273B63")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    content.append(summary_table)
    content.append(Spacer(1, 20))

    content.append(
        Paragraph("Column Information", styles["Heading2"])
    )

    column_data = [["Column", "Data Type", "Missing Values"]]

    for column in df.columns:
        column_data.append([
            str(column),
            str(df[column].dtype),
            f"{df[column].isnull().sum():,}"
        ])

    column_table = Table(
        column_data,
        repeatRows=1,
        colWidths=[180, 120, 100]
    )

    column_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#273B63")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 6),
        ("FONTSIZE", (0, 0), (-1, -1), 8)
    ]))

    content.append(column_table)

    document.build(content)

    buffer.seek(0)

    return buffer.getvalue()
