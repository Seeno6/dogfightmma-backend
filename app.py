"""
Dog Fight MMA — Form backend
Receives base64 PDF + XLSX, emails both to seanselleck@gmail.com
Deploy free on Render.com
"""
import base64, os, smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email import encoders
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

GMAIL_USER     = os.environ.get("GMAIL_USER", "")
GMAIL_APP_PASS = os.environ.get("GMAIL_APP_PASS", "")
TO_EMAIL       = "seanselleck@gmail.com"   # ← change to info@dogfightmma.com when ready

def attach_file(msg, b64_data, filename, mime_subtype):
    part = MIMEBase("application", mime_subtype)
    part.set_payload(base64.b64decode(b64_data))
    encoders.encode_base64(part)
    part.add_header("Content-Disposition", f'attachment; filename="{filename}"')
    msg.attach(part)

def send_email(pdf_b64, pdf_name, xlsx_b64, xlsx_name, participant):
    msg = MIMEMultipart()
    msg["From"]    = GMAIL_USER
    msg["To"]      = TO_EMAIL
    msg["Subject"] = f"New Waiver & Enrollment — {participant} — {datetime.now().strftime('%b %d, %Y')}"
    msg.attach(MIMEText(
        f"New submission received.\n\nParticipant: {participant}\nSubmitted: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}\n\nSee attached PDF (waiver/enrollment) and Excel spreadsheet (member records).\n\n—\nDog Fight MMA\n115 Liberty Drive, Jacksonville NC 28546",
        "plain"
    ))
    attach_file(msg, pdf_b64,  pdf_name,  "pdf")
    attach_file(msg, xlsx_b64, xlsx_name, "vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
        s.login(GMAIL_USER, GMAIL_APP_PASS)
        s.sendmail(GMAIL_USER, TO_EMAIL, msg.as_string())

@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "Dog Fight MMA backend running"}), 200

@app.route("/submit", methods=["POST"])
def submit():
    try:
        data = request.get_json(force=True)
        if not data:
            return jsonify({"error": "No data"}), 400
        send_email(
            data.get("pdf_base64",""),  data.get("pdf_filename","waiver.pdf"),
            data.get("xlsx_base64",""), data.get("xlsx_filename","members.xlsx"),
            data.get("participant_name","Unknown")
        )
        return jsonify({"success": True}), 200
    except smtplib.SMTPAuthenticationError:
        return jsonify({"error": "Gmail auth failed — check GMAIL_USER and GMAIL_APP_PASS"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
