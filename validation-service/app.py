"""FreshCart validation microservice (Python / Flask).

The Node API calls this service to:
  * score password strength (and reject common / personal passwords)
  * validate delivery addresses (Indian pincode and mobile number)
"""
import os
import re

from flask import Flask, jsonify, request

app = Flask(__name__)

COMMON_PASSWORDS = {
    "password", "password1", "password123", "12345678", "123456789", "1234567890",
    "qwerty123", "qwertyuiop", "iloveyou", "admin123", "welcome1", "welcome123",
    "letmein123", "abc12345", "freshcart", "freshcart123", "grocery123",
}

PINCODE_RE = re.compile(r"^[1-9][0-9]{5}$")
PHONE_RE = re.compile(r"^[6-9]\d{9}$")
LABELS = ("weak", "weak", "fair", "good", "strong")


@app.get("/health")
def health():
    return jsonify(status="ok", service="freshcart-validation")


@app.post("/password-strength")
def password_strength():
    data = request.get_json(silent=True) or {}
    password = str(data.get("password", ""))
    email = str(data.get("email", "")).lower()
    name = str(data.get("name", "")).lower()

    classes = sum(
        bool(re.search(p, password)) for p in (r"[a-z]", r"[A-Z]", r"\d", r"[^A-Za-z0-9]")
    )
    score = classes
    feedback = []

    if len(password) < 8:
        feedback.append("Use at least 8 characters")
    if not re.search(r"[a-z]", password):
        feedback.append("Add a lower-case letter")
    if not re.search(r"[A-Z]", password):
        feedback.append("Add an upper-case letter")
    if not re.search(r"\d", password):
        feedback.append("Add a number")
    if classes < 3 and len(password) >= 8:
        feedback.append("Mix at least three of: lower-case, upper-case, numbers, symbols")

    lowered = password.lower()
    if lowered in COMMON_PASSWORDS:
        feedback.append("This password is too common")
        score = min(score, 1)

    email_local = email.split("@")[0]
    personal_parts = [p for p in re.split(r"[\s._\-+]+", name) + [email_local] if len(p) >= 3]
    if any(p in lowered for p in personal_parts):
        feedback.append("Do not include your name or email in the password")
        score = min(score, 1)

    if re.search(r"(.)\1{3,}", password):
        feedback.append("Avoid repeating the same character many times")
        score = min(score, 2)

    if len(password) < 8:
        score = min(score, 1)
    elif len(password) >= 12 and not feedback:
        score = 4

    valid = len(password) >= 8 and classes >= 3 and not feedback
    return jsonify(valid=valid, score=score, label=LABELS[score], feedback=feedback, source="python")


@app.post("/validate-address")
def validate_address():
    data = request.get_json(silent=True) or {}
    errors = {}

    for field, message in (
        ("fullName", "Full name is required"),
        ("line1", "Address line 1 is required"),
        ("city", "City is required"),
        ("state", "State is required"),
    ):
        if not str(data.get(field, "")).strip():
            errors[field] = message

    if not PINCODE_RE.match(str(data.get("pincode", "")).strip()):
        errors["pincode"] = "Enter a valid 6-digit pincode"
    if not PHONE_RE.match(str(data.get("phone", "")).strip()):
        errors["phone"] = "Enter a valid 10-digit mobile number"
    if data.get("label") not in (None, "Home", "Work", "Other"):
        errors["label"] = "Label must be Home, Work or Other"

    return jsonify(valid=not errors, errors=errors, source="python")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)), debug=True)
