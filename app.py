import io
from datetime import date

import streamlit as st
from reportlab.lib.pagesizes import LETTER
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

st.set_page_config(page_title="Proposal Generator", layout="centered")


def money(x):
    return f"${x:,.2f}"


def wrap_text(text, max_chars=90):
    """
    Wrap text while preserving paragraph breaks.
    """
    lines = []

    for paragraph in text.splitlines():
        if not paragraph.strip():
            lines.append("")
            continue

        words = paragraph.split()
        current = ""

        for word in words:
            test = f"{current} {word}".strip()

            if len(test) <= max_chars:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word

        if current:
            lines.append(current)

    return lines


def build_pdf(data, logo_bytes=None):
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=LETTER)
    width, height = LETTER

    y = height - 50

    # Logo
    if logo_bytes:
        try:
            logo = ImageReader(io.BytesIO(logo_bytes))
            pdf.drawImage(
                logo,
                40,
                y - 35,
                width=140,
                height=45,
                preserveAspectRatio=True,
                mask="auto",
            )
            y -= 55
        except Exception:
            pass

    # Business Information
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(40, y, data["company_name"])
    y -= 18

    pdf.setFont("Helvetica", 10)
    pdf.drawString(40, y, data["company_address"])
    y -= 14

    pdf.drawString(40, y, data["company_phone"])
    y -= 14

    pdf.drawString(40, y, data["company_email"])
    y -= 22

    # Proposal Information
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(40, y, f"Bill to: {data['bill_to']}")
    pdf.drawString(330, y, f"Proposal Date: {data['proposal_date']}")
    y -= 24

    # Property Address
    pdf.setFont("Helvetica", 10)

    for line in wrap_text(data["property_address"], 75):
        pdf.drawString(40, y, line)
        y -= 14

    y -= 8

    # Work Items
    for i, item in enumerate(data["items"], start=1):
        item_line = f"{item['date']}    {i}. {item['description']}"

        for line in wrap_text(item_line, 90):
            if y < 70:
                pdf.showPage()
                y = height - 50
                pdf.setFont("Helvetica", 10)

            pdf.drawString(40, y, line)
            y -= 14

        if item.get("price") not in (None, 0):
            pdf.drawRightString(570, y + 14, money(item["price"]))

        if y < 70:
            pdf.showPage()
            y = height - 50
            pdf.setFont("Helvetica", 10)

    # Total
    y -= 8

    if y < 70:
        pdf.showPage()
        y = height - 50

    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(40, y, f"Total amount: {money(data['total_amount'])}")

    # Optional Notes
    if data.get("notes", "").strip():
        y -= 30

        if y < 100:
            pdf.showPage()
            y = height - 50

        pdf.setFont("Helvetica-Bold", 10)
        pdf.drawString(40, y, "Additional Notes:")
        y -= 16

        pdf.setFont("Helvetica", 10)

        for line in wrap_text(data["notes"], 90):
            if y < 50:
                pdf.showPage()
                y = height - 50
                pdf.setFont("Helvetica", 10)

            if line == "":
                y -= 8
            else:
                pdf.drawString(40, y, line)
                y -= 14

    pdf.save()
    buffer.seek(0)

    return buffer


# -----------------------------
# Streamlit App
# -----------------------------

st.title("Construction Proposal Generator")

# Business Info
st.subheader("Business Info")

company_name = st.text_input(
    "Company name",
    "Bethesda Construction",
)

company_address = st.text_input(
    "Company address",
    "3 Mid Circle Dr, Maryland Heights MO 63043",
)

company_phone = st.text_input(
    "Company phone",
    "314-303-6842",
)

company_email = st.text_input(
    "Company email",
    "Jvalladares1969@ymail.com",
)

# Logo
st.subheader("Logo")

uploaded_logo = st.file_uploader(
    "Upload logo (optional)",
    type=["png", "jpg", "jpeg"],
)

# Proposal Info
st.subheader("Proposal Info")

bill_to = st.text_input("Bill to")

proposal_date = st.date_input(
    "Proposal date",
    value=date.today(),
)

property_address = st.text_input(
    "Property address"
)

# Work Items
st.subheader("Work Items")

num_items = st.number_input(
    "Number of work items",
    min_value=1,
    max_value=20,
    value=2,
    step=1,
)

items = []

for i in range(int(num_items)):
    st.markdown(f"**Item {i + 1}**")

    c1, c2, c3 = st.columns([1, 3, 1])

    with c1:
        item_date = st.date_input(
            "Date",
            value=date.today(),
            key=f"date_{i}",
        )

    with c2:
        description = st.text_input(
            "Description",
            key=f"desc_{i}",
        )

    with c3:
        price = st.number_input(
            "Price",
            min_value=0.0,
            value=0.0,
            step=50.0,
            key=f"price_{i}",
        )

    items.append(
        {
            "date": item_date.strftime("%m/%d/%Y"),
            "description": description,
            "price": price,
        }
    )

# Total
use_auto_total = st.checkbox(
    "Auto-calculate total from item prices",
    value=True,
)

if use_auto_total:
    total_amount = sum(item["price"] for item in items)
    st.write(f"**Total:** {money(total_amount)}")

else:
    total_amount = st.number_input(
        "Manual total amount",
        min_value=0.0,
        value=1500.0,
        step=100.0,
    )

# Optional Notes
st.subheader("Additional Notes")

notes = st.text_area(
    "Additional notes (optional)",
    placeholder=(
        "Enter any additional details, terms, exclusions, "
        "special instructions, or comments here..."
    ),
    height=120,
)

# Generate PDF
generate = st.button("Generate PDF")

if generate:
    logo_bytes = uploaded_logo.read() if uploaded_logo else None

    proposal_data = {
        "company_name": company_name,
        "company_address": company_address,
        "company_phone": company_phone,
        "company_email": company_email,
        "bill_to": bill_to,
        "proposal_date": proposal_date.strftime("%m/%d/%Y"),
        "property_address": property_address,
        "items": items,
        "total_amount": total_amount,
        "notes": notes,
    }

    pdf_file = build_pdf(
        proposal_data,
        logo_bytes=logo_bytes,
    )

    safe_name = (
        bill_to.strip().replace(" ", "_")
        if bill_to.strip()
        else "proposal"
    )

    st.download_button(
        label="Download Proposal PDF",
        data=pdf_file,
        file_name=f"{safe_name}_proposal.pdf",
        mime="application/pdf",
    )
