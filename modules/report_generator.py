
import os
import pandas as pd

from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)


def generate_pdf_report(
    df,
    output_path,
    cleaning_summary=None
):
    """
    Generate a professional PDF analytics report
    for an uploaded dataset.
    """

    if df is None or df.empty:
        raise ValueError("No dataset available for reporting.")

    os.makedirs(
        os.path.dirname(output_path) or ".",
        exist_ok=True
    )

    document = SimpleDocTemplate(
        output_path,
        pagesize=landscape(A4),
        rightMargin=35,
        leftMargin=35,
        topMargin=40,
        bottomMargin=35
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        textColor=colors.HexColor("#344B87"),
        alignment=TA_CENTER,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#344B87"),
        spaceBefore=12,
        spaceAfter=8
    )

    normal_style = styles["BodyText"]

    story = []

    # ------------------------------------------
    # 1. REPORT TITLE
    # ------------------------------------------

    story.append(
        Paragraph(
            "INTELLIGENT DATA ANALYTICS COPILOT",
            title_style
        )
    )

    story.append(
        Paragraph(
            "Automated Dataset Analysis Report",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 12))

    story.append(
        Paragraph(
            f"Report Generated: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}",
            normal_style
        )
    )

    story.append(Spacer(1, 18))

    # ------------------------------------------
    # 2. DATASET OVERVIEW
    # ------------------------------------------

    story.append(
        Paragraph("1. Dataset Overview", heading_style)
    )

    overview_data = [
        ["Metric", "Value"],
        ["Total Records", f"{df.shape[0]:,}"],
        ["Total Columns", f"{df.shape[1]:,}"],
        ["Missing Values", f"{int(df.isnull().sum().sum()):,}"],
        ["Duplicate Rows", f"{int(df.duplicated().sum()):,}"],
        ["Memory Usage", f"{df.memory_usage(deep=True).sum() / 1024:.2f} KB"]
    ]

    overview_table = Table(
        overview_data,
        colWidths=[220, 220]
    )

    overview_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#5269B4")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D9E0F0")),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F4F6FC")),
            ("PADDING", (0, 0), (-1, -1), 8)
        ])
    )

    story.append(overview_table)
    story.append(Spacer(1, 18))

    # ------------------------------------------
    # 3. COLUMN INFORMATION
    # ------------------------------------------

    story.append(
        Paragraph("2. Column Information", heading_style)
    )

    column_data = [
        ["Column Name", "Data Type", "Non-Null", "Unique Values"]
    ]

    for column in df.columns:
        column_data.append([
            str(column),
            str(df[column].dtype),
            str(df[column].notna().sum()),
            str(df[column].nunique())
        ])

    column_table = Table(
        column_data,
        repeatRows=1
    )

    column_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#5269B4")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D9E0F0")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor("#F1F4FA")
            ]),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("PADDING", (0, 0), (-1, -1), 6)
        ])
    )

    story.append(column_table)
    story.append(Spacer(1, 18))

    # ------------------------------------------
    # 4. MISSING VALUE ANALYSIS
    # ------------------------------------------

    story.append(
        Paragraph("3. Missing Value Analysis", heading_style)
    )

    missing_data = [
        ["Column", "Missing Values", "Missing Percentage"]
    ]

    for column in df.columns:

        missing_count = int(df[column].isnull().sum())

        missing_percentage = (
            missing_count / len(df)
        ) * 100

        missing_data.append([
            str(column),
            str(missing_count),
            f"{missing_percentage:.2f}%"
        ])

    missing_table = Table(
        missing_data,
        repeatRows=1
    )

    missing_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#5269B4")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D9E0F0")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor("#F1F4FA")
            ]),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("PADDING", (0, 0), (-1, -1), 6)
        ])
    )

    story.append(missing_table)
    story.append(Spacer(1, 18))

    # ------------------------------------------
    # 5. STATISTICAL SUMMARY
    # ------------------------------------------

    story.append(
        Paragraph("4. Statistical Summary", heading_style)
    )

    numeric_df = df.select_dtypes(include="number")

    if not numeric_df.empty:

        description = numeric_df.describe().round(2)

        stats_data = [
            ["Statistic"] + [
                str(column) for column in description.columns
            ]
        ]

        for index, row in description.iterrows():

            stats_data.append([
                str(index)
            ] + [
                str(value) for value in row.values
            ])

        stats_table = Table(
            stats_data,
            repeatRows=1
        )

        stats_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#5269B4")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D9E0F0")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                    colors.white,
                    colors.HexColor("#F1F4FA")
                ]),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("PADDING", (0, 0), (-1, -1), 5)
            ])
        )

        story.append(stats_table)

    else:

        story.append(
            Paragraph(
                "No numerical columns are available.",
                normal_style
            )
        )

    story.append(Spacer(1, 18))

    # ------------------------------------------
    # 6. DATA CLEANING SUMMARY
    # ------------------------------------------

    if cleaning_summary:

        story.append(
            Paragraph("5. Data Cleaning Summary", heading_style)
        )

        cleaning_data = [
            ["Metric", "Value"]
        ]

        for key, value in cleaning_summary.items():

            cleaning_data.append([
                str(key),
                str(value)
            ])

        cleaning_table = Table(
            cleaning_data,
            colWidths=[220, 220]
        )

        cleaning_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#5269B4")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D9E0F0")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                    colors.white,
                    colors.HexColor("#F1F4FA")
                ]),
                ("PADDING", (0, 0), (-1, -1), 7)
            ])
        )

        story.append(cleaning_table)

    # ------------------------------------------
    # 7. DATA PREVIEW
    # ------------------------------------------

    story.append(PageBreak())

    story.append(
        Paragraph("6. Dataset Preview", heading_style)
    )

    preview_df = df.head(10).fillna("Missing")

    preview_data = [
        [str(column) for column in preview_df.columns]
    ]

    for _, row in preview_df.iterrows():

        preview_data.append([
            str(value)[:40] for value in row.values
        ])

    preview_table = Table(
        preview_data,
        repeatRows=1
    )

    preview_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#5269B4")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#D9E0F0")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor("#F1F4FA")
            ]),
            ("FONTSIZE", (0, 0), (-1, -1), 6),
            ("PADDING", (0, 0), (-1, -1), 4)
        ])
    )

    story.append(preview_table)

    # ------------------------------------------
    # 8. BUILD PDF
    # ------------------------------------------

    document.build(story)

    return output_path
