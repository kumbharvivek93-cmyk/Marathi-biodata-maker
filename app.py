from io import BytesIO
from pathlib import Path

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)
from weasyprint import HTML

app = Flask(__name__)
app.secret_key = "vivekkalisir"

PDF_PRICE = 20

FIELD_SECTIONS = [
    {
        "title": "वैयक्तिक माहिती",
        "description": "मुलभूत माहिती नीट भरल्यास बायोडाटा आकर्षक आणि स्पष्ट दिसतो.",
        "fields": [
            {
                "name": "full_name",
                "label": "पूर्ण नाव",
                "type": "text",
                "required": True,
                "placeholder": "उदा. कु. सायली देशमुख",
                "width": 6,
            },
            {
                "name": "birth_date",
                "label": "जन्मतारीख",
                "type": "date",
                "required": True,
                "placeholder": "",
                "width": 3,
            },
            {
                "name": "birth_time",
                "label": "जन्मवेळ",
                "type": "text",
                "required": False,
                "placeholder": "उदा. सकाळी ८:३०",
                "width": 3,
            },
            {
                "name": "height",
                "label": "उंची",
                "type": "text",
                "required": False,
                "placeholder": "उदा. 5 फूट 4 इंच",
                "width": 3,
            },
            {
                "name": "city",
                "label": "शहर",
                "type": "text",
                "required": False,
                "placeholder": "उदा. पुणे",
                "width": 3,
            },
            {
                "name": "district",
                "label": "जिल्हा",
                "type": "text",
                "required": False,
                "placeholder": "उदा. पुणे",
                "width": 3,
            },
            {
                "name": "caste",
                "label": "जात / धर्म",
                "type": "text",
                "required": False,
                "placeholder": "उदा. मराठा",
                "width": 3,
            },
            {
                "name": "subcaste",
                "label": "उपजात / गोत्र",
                "type": "text",
                "required": False,
                "placeholder": "उदा. कश्यप",
                "width": 6,
            },
            {
                "name": "mobile",
                "label": "मोबाईल क्रमांक",
                "type": "tel",
                "required": True,
                "placeholder": "उदा. 9876543210",
                "width": 3,
            },
            {
                "name": "email",
                "label": "ईमेल",
                "type": "email",
                "required": False,
                "placeholder": "उदा. name@email.com",
                "width": 3,
            },
        ],
    },
    {
        "title": "शिक्षण व व्यवसाय",
        "description": "शैक्षणिक आणि व्यावसायिक माहिती संक्षिप्त व प्रभावी ठेवा.",
        "fields": [
            {
                "name": "education",
                "label": "शिक्षण",
                "type": "text",
                "required": True,
                "placeholder": "उदा. बी.ई. कॉम्प्युटर",
                "width": 6,
            },
            {
                "name": "occupation",
                "label": "व्यवसाय / नोकरी",
                "type": "text",
                "required": True,
                "placeholder": "उदा. सॉफ्टवेअर इंजिनिअर",
                "width": 6,
            },
            {
                "name": "annual_income",
                "label": "वार्षिक उत्पन्न",
                "type": "text",
                "required": False,
                "placeholder": "उदा. 6 लाख",
                "width": 4,
            },
            {
                "name": "work_location",
                "label": "कामाचे ठिकाण",
                "type": "text",
                "required": False,
                "placeholder": "उदा. हिंजवडी, पुणे",
                "width": 4,
            },
            {
                "name": "hobbies",
                "label": "छंद",
                "type": "textarea",
                "required": False,
                "placeholder": "उदा. वाचन, प्रवास, संगीत",
                "width": 4,
            },
        ],
    },
    {
        "title": "कुटुंब माहिती",
        "description": "कुटुंबातील प्रमुख माहिती इथे नमूद करा.",
        "fields": [
            {
                "name": "father_name",
                "label": "वडिलांचे नाव",
                "type": "text",
                "required": False,
                "placeholder": "उदा. श्री. राजेंद्र देशमुख",
                "width": 4,
            },
            {
                "name": "mother_name",
                "label": "आईचे नाव",
                "type": "text",
                "required": False,
                "placeholder": "उदा. सौ. मीनल देशमुख",
                "width": 4,
            },
            {
                "name": "siblings",
                "label": "भावंडे",
                "type": "text",
                "required": False,
                "placeholder": "उदा. एक भाऊ, एक बहीण",
                "width": 4,
            },
            {
                "name": "address",
                "label": "संपूर्ण पत्ता",
                "type": "textarea",
                "required": True,
                "placeholder": "उदा. फ्लॅट नंबर, परिसर, शहर, जिल्हा",
                "width": 12,
            },
        ],
    },
    {
        "title": "अपेक्षा",
        "description": "जोडीदाराबद्दलच्या अपेक्षा सौम्य आणि स्पष्ट शब्दांत लिहा.",
        "fields": [
            {
                "name": "expectations",
                "label": "जोडीदाराबद्दल अपेक्षा",
                "type": "textarea",
                "required": False,
                "placeholder": "उदा. समजूतदार, कुटुंबाभिमुख आणि शिक्षित जोडीदार अपेक्षित",
                "width": 12,
            }
        ],
    },
]


def collect_biodata(form):
    biodata = {}
    for section in FIELD_SECTIONS:
        for field in section["fields"]:
            biodata[field["name"]] = form.get(field["name"], "").strip()
    return biodata


def validate_biodata(biodata):
    required_fields = [
        ("पूर्ण नाव", "full_name"),
        ("जन्मतारीख", "birth_date"),
        ("मोबाईल क्रमांक", "mobile"),
        ("शिक्षण", "education"),
        ("व्यवसाय / नोकरी", "occupation"),
        ("संपूर्ण पत्ता", "address"),
    ]
    missing = [label for label, key in required_fields if not biodata.get(key)]
    return missing


def build_display_sections(biodata):
    display_sections = []
    for section in FIELD_SECTIONS:
        fields = []
        for field in section["fields"]:
            value = biodata.get(field["name"], "").strip()
            if value:
                fields.append({"label": field["label"], "value": value})
        if fields:
            display_sections.append(
                {
                    "title": section["title"],
                    "description": section["description"],
                    "fields": fields,
                }
            )
    return display_sections


def get_payment_qr_filename():
    for filename in (
        "payment-qr.png",
        "payment-qr.jpg",
        "payment-qr.jpeg",
        "payment-qr.webp",
    ):
        if Path(app.static_folder, filename).exists():
            return filename, True
    return "payment-qr-placeholder.svg", False


@app.route("/", methods=["GET", "POST"])
def home():
    form_data = session.get("biodata", {})

    if request.method == "POST":
        biodata = collect_biodata(request.form)
        missing_fields = validate_biodata(biodata)

        if missing_fields:
            flash(
                "कृपया ही माहिती भरा: " + ", ".join(missing_fields),
                "danger",
            )
            return render_template(
                "index.html",
                form_sections=FIELD_SECTIONS,
                form_data=biodata,
            )

        session["biodata"] = biodata
        session.pop("payment", None)
        flash("बायोडाटा तयार झाला. आता प्रिव्ह्यू पाहू शकता.", "success")
        return redirect(url_for("preview_biodata"))

    return render_template(
        "index.html",
        form_sections=FIELD_SECTIONS,
        form_data=form_data,
    )


@app.route("/preview")
def preview_biodata():
    biodata = session.get("biodata")
    if not biodata:
        flash("सुरुवातीला बायोडाटा फॉर्म भरा.", "warning")
        return redirect(url_for("home"))

    return render_template(
        "preview.html",
        biodata=biodata,
        display_sections=build_display_sections(biodata),
        payment=session.get("payment"),
        pdf_price=PDF_PRICE,
    )


@app.route("/payment", methods=["GET", "POST"])
def payment():
    biodata = session.get("biodata")
    if not biodata:
        flash("पेमेंट पान उघडण्यापूर्वी बायोडाटा तयार करा.", "warning")
        return redirect(url_for("home"))

    if request.method == "POST":
        payer_name = request.form.get("payer_name", "").strip()
        transaction_id = request.form.get("transaction_id", "").strip().upper()

        if not payer_name or not transaction_id:
            flash("पेमेंट केल्यानंतर नाव आणि ट्रान्झॅक्शन आयडी भरणे आवश्यक आहे.", "danger")
        elif len(transaction_id) < 6:
            flash("ट्रान्झॅक्शन आयडी किमान 6 अक्षरांचा असावा.", "danger")
        else:
            session["payment"] = {
                "payer_name": payer_name,
                "transaction_id": transaction_id,
                "amount": PDF_PRICE,
            }
            flash("पेमेंट तपशील सेव्ह झाले. आता PDF डाउनलोड बटन उपलब्ध आहे.", "success")
            return redirect(url_for("payment"))

    qr_filename, qr_ready = get_payment_qr_filename()
    return render_template(
        "payment.html",
        biodata=biodata,
        payment=session.get("payment"),
        pdf_price=PDF_PRICE,
        qr_filename=qr_filename,
        qr_ready=qr_ready,
    )


@app.route("/download-pdf")
def download_pdf():
    biodata = session.get("biodata")
    payment_details = session.get("payment")

    if not biodata:
        flash("सुरुवातीला बायोडाटा तयार करा.", "warning")
        return redirect(url_for("home"))

    if not payment_details:
        flash("PDF डाउनलोड करण्यापूर्वी Rs 20 पेमेंट स्टेप पूर्ण करा.", "warning")
        return redirect(url_for("payment"))

    html = render_template(
        "pdf_template.html",
        biodata=biodata,
        display_sections=build_display_sections(biodata),
        payment=payment_details,
        pdf_price=PDF_PRICE,
    )

    pdf_buffer = BytesIO()
    HTML(string=html, base_url=app.root_path).write_pdf(pdf_buffer)
    pdf_buffer.seek(0)

    return send_file(
        pdf_buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name="marathi-biodata.pdf",
    )


@app.route("/reset")
def reset():
    session.clear()
    flash("नवीन बायोडाटासाठी फॉर्म रिकामा केला आहे.", "success")
    return redirect(url_for("home"))


