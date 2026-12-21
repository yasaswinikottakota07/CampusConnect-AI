import os
import secrets

from flask import Flask, render_template, request
from flask import Response, redirect, session

from database import init_db, record_entry
from database import get_records, record_exit

from registered_users import verify_student, verify_faculty

app = Flask(__name__)

app.secret_key = (
    os.environ.get("FLASK_SECRET_KEY")
    or secrets.token_hex(32)
)

app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

init_db()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/student", methods=["GET", "POST"])
def student():

    if request.method == "POST":

        name = request.form.get("name", "").strip()

        student_id = request.form.get(
            "student_id", ""
        ).strip().upper()

        if not name or not student_id:
            return "Please enter all details", 400

        if not verify_student(student_id, name):
            return """
            <h1>Invalid Student Details!</h1>
            <p>Please enter a registered name and ID.</p>
            <a href="/student">Try Again</a>
            """, 403

        record_entry(name, "Student", student_id)

        return """
        <h1>Student Check-In Successful!</h1>
        <p>Your entry time has been recorded.</p>
        <a href="/">Back to Home</a>
        """

    return render_template("student.html")


@app.route("/faculty", methods=["GET", "POST"])
def faculty():

    if request.method == "POST":

        name = request.form.get("name", "").strip()

        faculty_id = request.form.get(
            "faculty_id", ""
        ).strip().upper()

        department = request.form.get(
            "department", ""
        ).strip()

        if not name or not faculty_id or not department:
            return "Please enter all details", 400

        if not verify_faculty(faculty_id, name, department):
            return """
            <h1>Invalid Faculty Details!</h1>
            <p>Please check your name, ID and department.</p>
            <a href="/faculty">Try Again</a>
            """, 403

        record_entry(
            name, "Faculty", faculty_id, department
        )

        return """
        <h1>Faculty Check-In Successful!</h1>
        <p>Your entry time has been recorded.</p>
        <a href="/">Back to Home</a>
        """

    return render_template("faculty.html")


def security_check():

    password = os.environ.get("SECURITY_PASSWORD")
    auth = request.authorization

    if not password:
        return "Security password is not configured.", 503

    if (
        not auth
        or auth.username != "admin"
        or not secrets.compare_digest(
            (auth.password or "").encode(),
            password.encode()
        )
    ):
        return Response(
            "Security login required",
            401,
            {
                "WWW-Authenticate":
                'Basic realm="Security Dashboard"'
            }
        )

    return None


@app.route("/dashboard")
def dashboard():

    denied = security_check()

    if denied is not None:
        return denied

    records = get_records()

    if "checkout_token" not in session:
        session["checkout_token"] = secrets.token_urlsafe(32)

    return Response(
        render_template(
            "dashboard.html",
            records=records,
            checkout_token=session["checkout_token"]
        ),
        headers={"Cache-Control": "no-store"}
    )


@app.route("/checkout/<int:record_id>", methods=["POST"])
def checkout(record_id):

    denied = security_check()

    if denied is not None:
        return denied

    token = request.form.get("checkout_token", "")
    expected = session.get("checkout_token", "")

    if not expected or not secrets.compare_digest(
        token.encode(), expected.encode()
    ):
        return "Invalid request. Refresh the dashboard.", 400

    if not record_exit(record_id):
        return "Record not found or already checked out.", 400

    return redirect("/dashboard", code=303)


if __name__ == "__main__":
    app.run()
