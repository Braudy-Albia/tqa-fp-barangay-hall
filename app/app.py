"""Barangay Certificate Request System (Barangay Babag, Lapu-Lapu City).

IT-TESTQUA31 Final Project. Run from the app folder:  python app.py
Then open http://localhost:5000
"""
import os
import secrets
from datetime import date
from functools import wraps

from flask import Flask, abort, flash, g, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from db import connect, load_env
from logic import (DOCUMENT_TYPES, FEES, STATUSES, compute_fee, format_reference,
                   is_valid_reference, next_status, validate_release, validate_request)

load_env()
app = Flask(__name__)
# A random key is used when SECRET_KEY is not set in app/.env, so no secret is committed.
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)


# ---------- database per request ----------
def get_db():
    if "db" not in g:
        g.db = connect()
    return g.db


@app.teardown_appcontext
def close_db(_error):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def current_user():
    user_id = session.get("user_id")
    if user_id is None:
        return None
    return get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


@app.context_processor
def inject_user():
    return {"user": current_user()}


# ---------- access control (FR-01, FR-02) ----------
def login_required(role=None):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = current_user()
            if user is None:
                return redirect(url_for("login"))
            if role and user["role"] != role:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


def api_login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if current_user() is None:
            return jsonify({"error": "Login required"}), 401
        return view(*args, **kwargs)
    return wrapped


@app.errorhandler(403)
def forbidden(_error):
    return render_template("error.html", code=403, message="You do not have access to this page."), 403


@app.errorhandler(404)
def not_found(_error):
    if request.path.startswith("/api/"):
        return jsonify({"error": "Not found"}), 404
    return render_template("error.html", code=404, message="Page not found."), 404


# ---------- shared helpers ----------
def next_reference(conn):
    year = date.today().year
    row = conn.execute(
        "SELECT MAX(CAST(SUBSTR(reference_no, 11) AS INTEGER)) AS last FROM requests WHERE reference_no LIKE ?",
        (f"BRGY-{year}-%",),
    ).fetchone()
    return format_reference(year, (row["last"] or 0) + 1)


def create_request(data, user_id):
    """Validate and save a request. Returns (row, errors)."""
    errors = validate_request(data)
    if errors:
        return None, errors
    conn = get_db()
    reference = next_reference(conn)
    doc_type = data["document_type"].strip()
    conn.execute(
        """INSERT INTO requests (reference_no, user_id, document_type, full_name, purok, purpose,
           contact_number, fee, status, submitted_on)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Pending', ?)""",
        (reference, user_id, doc_type, data["full_name"].strip(), data["purok"].strip(),
         data["purpose"].strip(), data["contact_number"].strip(), compute_fee(doc_type),
         date.today().isoformat()),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM requests WHERE reference_no = ?", (reference,)).fetchone()
    return row, {}


def get_request_or_404(request_id):
    row = get_db().execute("SELECT * FROM requests WHERE id = ?", (request_id,)).fetchone()
    if row is None:
        abort(404)
    return row


def request_to_json(row):
    return {
        "reference_no": row["reference_no"],
        "document_type": row["document_type"],
        "full_name": row["full_name"],
        "purok": row["purok"],
        "purpose": row["purpose"],
        "fee": row["fee"],
        "status": row["status"],
        "submitted_on": row["submitted_on"],
        "release_date": row["release_date"],
    }


# ---------- login (FR-01) ----------
@app.route("/")
def index():
    user = current_user()
    if user is None:
        return redirect(url_for("login"))
    return redirect(url_for("secretary_home" if user["role"] == "secretary" else "resident_home"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = get_db().execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("index"))
        error = "Invalid username or password."
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------- resident pages (FR-03 to FR-06) ----------
@app.route("/resident")
@login_required("resident")
def resident_home():
    rows = get_db().execute(
        "SELECT * FROM requests WHERE user_id = ? ORDER BY id DESC", (session["user_id"],)
    ).fetchall()
    return render_template("resident_home.html", requests=rows)


@app.route("/resident/new", methods=["GET", "POST"])
@login_required("resident")
def new_request():
    form, errors = {}, {}
    if request.method == "POST":
        form = request.form.to_dict()
        row, errors = create_request(form, session["user_id"])
        if row is not None:
            flash(f"Request submitted. Your reference number is {row['reference_no']}. Fee: PHP {row['fee']}.")
            return redirect(url_for("resident_home"))
    return render_template("request_form.html", form=form, errors=errors,
                           document_types=DOCUMENT_TYPES, fees=FEES)


# ---------- secretary pages (FR-07 to FR-11) ----------
@app.route("/secretary")
@login_required("secretary")
def secretary_home():
    q = request.args.get("q", "").strip()
    status = request.args.get("status", "")
    doc_type = request.args.get("document_type", "")
    sql, params = "SELECT * FROM requests WHERE 1=1", []
    if q:
        # Escape LIKE wildcards so "%" and "_" are searched as plain text (DEF-04)
        safe = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        # Partial reference numbers also match (DEF-03)
        sql += " AND (reference_no LIKE ? ESCAPE '\\' OR full_name LIKE ? ESCAPE '\\')"
        params += [f"%{safe.upper()}%", f"%{safe}%"]
    if status in STATUSES:
        sql += " AND status = ?"
        params.append(status)
    if doc_type in DOCUMENT_TYPES:
        sql += " AND document_type = ?"
        params.append(doc_type)
    rows = get_db().execute(sql + " ORDER BY id DESC", params).fetchall()
    return render_template("secretary_home.html", requests=rows, q=q, status=status,
                           document_type=doc_type, statuses=STATUSES, document_types=DOCUMENT_TYPES)


@app.route("/secretary/request/<int:request_id>/edit", methods=["GET", "POST"])
@login_required("secretary")
def edit_request(request_id):
    row = get_request_or_404(request_id)
    if row["status"] == "Released":
        # A released certificate is final and cannot be changed (DEF-01)
        flash(f"Request {row['reference_no']} is already Released and cannot be edited.")
        return redirect(url_for("secretary_home"))
    form, errors = dict(row), {}
    if request.method == "POST":
        form = request.form.to_dict()
        errors = validate_request(form)
        if not errors:
            conn = get_db()
            conn.execute(
                """UPDATE requests SET document_type = ?, full_name = ?, purok = ?, purpose = ?,
                   contact_number = ?, fee = ? WHERE id = ?""",
                (form["document_type"].strip(), form["full_name"].strip(), form["purok"].strip(),
                 form["purpose"].strip(), form["contact_number"].strip(),
                 compute_fee(form["document_type"].strip()), request_id),
            )
            conn.commit()
            flash(f"Request {row['reference_no']} updated.")
            return redirect(url_for("secretary_home"))
    return render_template("request_edit.html", row=row, form=form, errors=errors,
                           document_types=DOCUMENT_TYPES, fees=FEES)


@app.route("/secretary/request/<int:request_id>/advance", methods=["POST"])
@login_required("secretary")
def advance_status(request_id):
    row = get_request_or_404(request_id)
    new_status = next_status(row["status"])
    if new_status is None:
        flash(f"Request {row['reference_no']} is already Released.")
    elif new_status == "Released":
        # Releasing needs the claimant and date (FR-11)
        return redirect(url_for("release_request", request_id=request_id))
    else:
        conn = get_db()
        conn.execute("UPDATE requests SET status = ? WHERE id = ?", (new_status, request_id))
        conn.commit()
        flash(f"Request {row['reference_no']} is now {new_status}.")
    return redirect(url_for("secretary_home"))


@app.route("/secretary/request/<int:request_id>/release", methods=["GET", "POST"])
@login_required("secretary")
def release_request(request_id):
    row = get_request_or_404(request_id)
    if row["status"] != "Ready for release":
        flash(f"Request {row['reference_no']} must be Ready for release first.")
        return redirect(url_for("secretary_home"))
    form, errors = {"release_date": date.today().isoformat()}, {}
    if request.method == "POST":
        form = request.form.to_dict()
        errors = validate_release(form.get("claimant_name"), form.get("release_date"),
                                  date.fromisoformat(row["submitted_on"]))
        if not errors:
            conn = get_db()
            conn.execute(
                "UPDATE requests SET status = 'Released', claimant_name = ?, release_date = ? WHERE id = ?",
                (form["claimant_name"].strip(), form["release_date"].strip(), request_id),
            )
            conn.commit()
            flash(f"Request {row['reference_no']} released to {form['claimant_name'].strip()}.")
            return redirect(url_for("secretary_home"))
    return render_template("release.html", row=row, form=form, errors=errors)


@app.route("/secretary/request/<int:request_id>/delete", methods=["POST"])
@login_required("secretary")
def delete_request(request_id):
    row = get_request_or_404(request_id)
    if row["status"] == "Released":
        # Keep the release record (DEF-02)
        flash(f"Request {row['reference_no']} is already Released and cannot be deleted.")
        return redirect(url_for("secretary_home"))
    conn = get_db()
    conn.execute("DELETE FROM requests WHERE id = ?", (request_id,))
    conn.commit()
    flash(f"Request {row['reference_no']} deleted.")
    return redirect(url_for("secretary_home"))


# ---------- JSON API (FR-12, FR-13) ----------
@app.route("/api/requests/<reference>", methods=["GET"])
@api_login_required
def api_get_request(reference):
    reference = reference.upper()
    if not is_valid_reference(reference):
        return jsonify({"error": "Invalid reference format. Use BRGY-YYYY-NNNN."}), 400
    user = current_user()
    row = get_db().execute("SELECT * FROM requests WHERE reference_no = ?", (reference,)).fetchone()
    # A resident can only see their own requests
    if row is None or (user["role"] == "resident" and row["user_id"] != user["id"]):
        return jsonify({"error": "Request not found"}), 404
    return jsonify(request_to_json(row)), 200


@app.route("/api/requests", methods=["POST"])
@api_login_required
def api_create_request():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Send the request as a JSON object."}), 400
    data = {key: str(value) for key, value in data.items() if value is not None}
    row, errors = create_request(data, session["user_id"])
    if errors:
        return jsonify({"error": "Validation failed", "fields": errors}), 400
    return jsonify(request_to_json(row)), 201


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=os.environ.get("FLASK_DEBUG") == "1")
