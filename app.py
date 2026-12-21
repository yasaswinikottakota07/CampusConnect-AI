import os
import secrets

from flask import Flask, render_template, request, Response
from database import init_db, record_entry, get_records

app = Flask(__name__)

init_db()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/student", methods=["GET", "POST"])
def student():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        student_id = request.form.get("student_id", "").strip()

        if not name or not student_id:
            return "Please enter all details", 400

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
        faculty_id = request.form.get("faculty_id", "").strip()
        department = request.form.get("department", "").strip()

        if not name or not faculty_id or not department:
            return "Please enter all details", 400

        record_entry(name, "Faculty", faculty_id, department)

        return """
        <h1>Faculty Check-In Successful!</h1>
        <p>Your entry time has been recorded.</p>
        <a href="/">Back to Home</a>
        """

    return render_template("faculty.html")


@app.route("/dashboard")
def dashboard():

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
            {"WWW-Authenticate": 'Basic realm="Security Dashboard"'}
        )

    records = get_records()

    return Response(
        render_template("dashboard.html", records=records),
        headers={"Cache-Control": "no-store"}
    )


if __name__ == "__main__":
    app.run()
