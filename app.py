
from flask import (
    Flask,
    render_template,
    request,
    send_file
)

import pandas as pd
from pathlib import Path
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Preformatted
)


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sickle_sequence_dataset.csv"
)


# --------------------------------------------------
# LOAD DATASET
# --------------------------------------------------

def load_data():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    df = pd.read_csv(
        DATASET_PATH,
        dtype={"VariationID": "string"}
    )

    df["VariationID"] = (
        df["VariationID"].fillna("").str.strip()
    )

    return df


# --------------------------------------------------
# DASHBOARD STATISTICS
# --------------------------------------------------

def get_statistics(df):
    return {
        "total": len(df),

        "snv": int(
            (df["VariantType"] == "SNV").sum()
        ),

        "deletion": int(
            (df["VariantType"] == "Deletion_or_Complex").sum()
        ),

        "insertion": int(
            (df["VariantType"] == "Insertion_or_Complex").sum()
        ),

        "pathogenic": int(
            (df["EvidenceCategory"] == "Pathogenic").sum()
        ),

        "uncertain": int(
            (df["EvidenceCategory"] == "Uncertain significance").sum()
        ),

        "benign": int(
            (df["EvidenceCategory"] == "Benign").sum()
        )
    }


# --------------------------------------------------
# DNA SEQUENCE COMPARISON
# --------------------------------------------------

def compare_sequences(reference, alternate):
    reference = str(reference or "")
    alternate = str(alternate or "")

    prefix_length = 0

    while (
        prefix_length < len(reference)
        and prefix_length < len(alternate)
        and reference[prefix_length] == alternate[prefix_length]
    ):
        prefix_length += 1

    suffix_length = 0

    while (
        suffix_length < len(reference) - prefix_length
        and suffix_length < len(alternate) - prefix_length
        and reference[-1 - suffix_length]
        == alternate[-1 - suffix_length]
    ):
        suffix_length += 1

    reference_end = len(reference) - suffix_length
    alternate_end = len(alternate) - suffix_length

    return {
        "ref_before": reference[:prefix_length],
        "ref_changed": reference[prefix_length:reference_end],
        "ref_after": reference[reference_end:],

        "alt_before": alternate[:prefix_length],
        "alt_changed": alternate[prefix_length:alternate_end],
        "alt_after": alternate[alternate_end:],

        "change_position": prefix_length + 1
    }


# --------------------------------------------------
# FIND VARIANT BY CLINVAR VARIATION ID
# --------------------------------------------------

def find_variant(variation_id):
    df = load_data()

    matches = df[
        df["VariationID"] == str(variation_id).strip()
    ]

    if matches.empty:
        return None

    result = matches.iloc[0].to_dict()

    result["sequence_diff"] = compare_sequences(
        result.get("ReferenceSequence", ""),
        result.get("AlternateSequence", "")
    )

    return result


# --------------------------------------------------
# DASHBOARD AND VARIANT SEARCH
# --------------------------------------------------

@app.route("/", methods=["GET", "POST"])
def index():
    df = load_data()
    stats = get_statistics(df)

    result = None
    message = ""
    search_id = ""

    if request.method == "POST":
        search_id = request.form.get(
            "variation_id", ""
        ).strip()

        if not search_id:
            message = "Please enter a VariationID."

        elif not search_id.isdigit():
            message = "VariationID must contain digits only."

        else:
            result = find_variant(search_id)

            if result is None:
                message = (
                    f"VariationID {search_id} was not found "
                    f"in the current {len(df)}-record dataset."
                )

    variants = df[
        [
            "VariationID",
            "VariantName",
            "VariantType",
            "EvidenceCategory"
        ]
    ].to_dict(orient="records")

    return render_template(
        "index.html",
        stats=stats,
        result=result,
        message=message,
        search_id=search_id,
        variants=variants
    )


# --------------------------------------------------
# PDF REPORT GENERATION
# --------------------------------------------------

@app.route("/download/<variation_id>")
def download_report(variation_id):
    result = find_variant(variation_id)

    if result is None:
        return "VariationID not found.", 404

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#123b5d"),
        fontSize=22,
        spaceAfter=12
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#128585"),
        spaceBefore=12,
        spaceAfter=8
    )

    sequence_style = ParagraphStyle(
        "DNASequence",
        parent=styles["Code"],
        fontName="Courier",
        fontSize=7,
        leading=10,
        wordWrap="CJK"
    )

    story = []

    story.append(
        Paragraph("GeneScope", title_style)
    )

    story.append(
        Paragraph(
            "HBB DNA Variant Analysis Report",
            styles["Heading2"]
        )
    )

    story.append(
        Paragraph(
            "Generated on: "
            + datetime.now().strftime("%d %B %Y, %I:%M %p"),
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 10))

    # Variant information

    story.append(
        Paragraph("1. Variant Information", heading_style)
    )

    fields = [
        ["Field", "Value"],
        ["ClinVar VariationID", result.get("VariationID", "")],
        ["Variant Name", result.get("VariantName", "")],
        ["Variant Type", result.get("VariantType", "")],
        ["Reference Allele", result.get("ReferenceAllele", "")],
        ["Alternate Allele", result.get("AlternateAllele", "")],
        ["Evidence Category", result.get("EvidenceCategory", "")],
        ["Review Evidence", result.get("ReviewEvidence", "")],
        ["Condition Association", result.get("Conditions", "")]
    ]

    safe_fields = [
        [str(escape(str(cell))) for cell in row]
        for row in fields
    ]

    table = Table(
        safe_fields,
        colWidths=[48 * mm, 112 * mm]
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#123b5d")),

        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

        ("BACKGROUND", (0, 1), (0, -1),
         colors.HexColor("#eaf2f7")),

        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),

        ("PADDING", (0, 0), (-1, -1), 7),

        ("VALIGN", (0, 0), (-1, -1), "TOP")
    ]))

    story.append(table)

    # DNA sequence comparison

    story.append(
        Paragraph("2. DNA Sequence Comparison", heading_style)
    )

    reference = str(result.get("ReferenceSequence", ""))
    alternate = str(result.get("AlternateSequence", ""))

    story.append(
        Paragraph("Reference DNA Sequence", styles["Heading4"])
    )

    story.append(
        Preformatted(
            "\n".join(
                reference[i:i + 60]
                for i in range(0, len(reference), 60)
            ),
            sequence_style
        )
    )

    story.append(
        Paragraph("Alternate DNA Sequence", styles["Heading4"])
    )

    story.append(
        Preformatted(
            "\n".join(
                alternate[i:i + 60]
                for i in range(0, len(alternate), 60)
            ),
            sequence_style
        )
    )

    diff = result["sequence_diff"]

    story.append(
        Paragraph(
            "First difference position in displayed sequence: "
            + str(diff["change_position"]),
            styles["Normal"]
        )
    )

    # Sequence statistics

    story.append(
        Paragraph("3. DNA Sequence Statistics", heading_style)
    )

    reference_gc = (
        (reference.count("G") + reference.count("C"))
        / len(reference) * 100
        if reference else 0
    )

    alternate_gc = (
        (alternate.count("G") + alternate.count("C"))
        / len(alternate) * 100
        if alternate else 0
    )

    story.append(
        Paragraph(
            f"Reference GC Content: {reference_gc:.2f}%",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"Alternate GC Content: {alternate_gc:.2f}%",
            styles["Normal"]
        )
    )

    # Scientific disclaimer

    story.append(
        Paragraph("4. Scientific Disclaimer", heading_style)
    )

    story.append(
        Paragraph(
            "This report is generated by a research prototype using "
            "ClinVar variant records. A variant classification does "
            "not establish a patient's diagnosis. Clinical interpretation "
            "requires appropriate genetic testing and medical evaluation.",
            styles["Normal"]
        )
    )

    document.build(story)

    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"GeneScope_Report_{variation_id}.pdf",
        mimetype="application/pdf"
    )


# --------------------------------------------------
# PATIENT DNA SEQUENCE UPLOAD
# --------------------------------------------------

@app.route("/upload-sequence", methods=["GET", "POST"])
def upload_sequence():
    result = None
    message = ""

    if request.method == "POST":
        uploaded_file = request.files.get("dna_file")

        if not uploaded_file or uploaded_file.filename == "":
            message = "Please select a DNA sequence file."

        elif Path(uploaded_file.filename).suffix.lower() not in [
            ".fasta", ".fa", ".txt"
        ]:
            message = "Only FASTA, FA and TXT files are supported."

        else:
            try:
                content = uploaded_file.read().decode("utf-8")

                # Parse FASTA or plain-text sequence.
                lines = content.splitlines()

                sequence_lines = []

                for line in lines:
                    line = line.strip()

                    if not line:
                        continue

                    # Ignore FASTA header lines.
                    if line.startswith(">"):
                        continue

                    sequence_lines.append(line)

                sequence = "".join(sequence_lines).upper()

                allowed = set("ACGTN")

                if not sequence:
                    message = (
                        "The uploaded file contains no DNA sequence."
                    )

                elif any(base not in allowed for base in sequence):
                    message = (
                        "Invalid DNA sequence. "
                        "Use only A, C, G, T and N."
                    )

                else:
                    gc_count = (
                        sequence.count("G") + sequence.count("C")
                    )

                    result = {
                        "length": len(sequence),

                        "gc_content": round(
                            gc_count / len(sequence) * 100, 2
                        ),

                        "a_count": sequence.count("A"),
                        "t_count": sequence.count("T"),
                        "g_count": sequence.count("G"),
                        "c_count": sequence.count("C"),
                        "n_count": sequence.count("N"),

                        "sequence_preview": sequence[:300]
                    }

            except UnicodeDecodeError:
                message = (
                    "Please upload a valid text-based DNA file."
                )

    return render_template(
        "upload_result.html",
        result=result,
        message=message
    )


# --------------------------------------------------
# FILE SIZE ERROR
# --------------------------------------------------

@app.errorhandler(413)
def file_too_large(error):
    return (
        "File is too large. Maximum upload size is 2 MB.",
        413
    )


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
