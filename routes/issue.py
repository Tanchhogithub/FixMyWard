import os
from uuid import uuid4

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    session,
    flash,
)

from werkzeug.utils import secure_filename

from models.issue import (
    create_issue,
    get_user_issues,
    get_issue_by_id,
    get_map_issues,
    get_issue_updates,
)


issue = Blueprint("issue", __name__)


UPLOAD_FOLDER = "static/uploads"


# --------------------------------------------------
# REPORT A NEW ISSUE
# --------------------------------------------------

@issue.route("/report", methods=["GET", "POST"])
def report():

    # User must be logged in
    if "user_id" not in session:
        return redirect("/login")


    # Only citizens can report issues
    if session.get("role") != "citizen":

        flash("Only citizens can report civic issues.")

        if session.get("role") == "admin":
            return redirect("/admin/dashboard")

        if session.get("role") == "officer":
            return redirect("/officer/dashboard")

        return redirect("/")


    # --------------------------------------------------
    # SUBMIT REPORT
    # --------------------------------------------------

    if request.method == "POST":

        category = request.form["category"]

        title = request.form["title"]

        description = request.form["description"]

        latitude = request.form["latitude"]

        longitude = request.form["longitude"]


        # --------------------------------------------------
        # IMAGE UPLOAD
        # --------------------------------------------------

        image_path = ""

        image = request.files.get("image")


        if image and image.filename != "":

            filename = secure_filename(
                image.filename
            )


            extension = filename.rsplit(
                ".",
                1
            )[1]


            filename = f"{uuid4()}.{extension}"


            image.save(
                os.path.join(
                    UPLOAD_FOLDER,
                    filename,
                )
            )


            image_path = f"uploads/{filename}"


        # --------------------------------------------------
        # CREATE ISSUE
        # --------------------------------------------------

        create_issue(
            session["user_id"],
            category,
            title,
            description,
            image_path,
            latitude,
            longitude,
        )


        flash(
            "Issue reported successfully!"
        )


        return redirect("/report")


    return render_template(
        "issue/report.html"
    )


# --------------------------------------------------
# CITIZEN'S REPORTS
# --------------------------------------------------

@issue.route("/my-reports")
def my_reports():

    # User must be logged in
    if "user_id" not in session:
        return redirect("/login")


    # Only citizens can access their reports
    if session.get("role") != "citizen":

        if session.get("role") == "admin":
            return redirect("/admin/dashboard")

        if session.get("role") == "officer":
            return redirect("/officer/dashboard")

        return redirect("/")


    issues = get_user_issues(
        session["user_id"]
    )


    return render_template(
        "issue/my_reports.html",
        issues=issues,
    )


# --------------------------------------------------
# CITIZEN ISSUE DETAILS
# --------------------------------------------------

@issue.route("/issue/<int:issue_id>")
def issue_detail(issue_id):

    # Only logged-in users can view issue details
    if "user_id" not in session:
        return redirect("/login")


    # Get issue
    issue_data = get_issue_by_id(
        issue_id
    )


    if not issue_data:

        flash(
            "Issue not found."
        )

        return redirect("/my-reports")


    # Get status/comment history
    updates = get_issue_updates(
        issue_id
    )


    return render_template(
        "issue/issue_detail.html",
        issue=issue_data,
        updates=updates
    )


# --------------------------------------------------
# PUBLIC ISSUE MAP
# --------------------------------------------------

@issue.route("/map")
def public_map():

    issues = get_map_issues()


    return render_template(
        "issue/map.html",
        issues=issues,
    )


# --------------------------------------------------
# PUBLIC ISSUE DETAILS
# --------------------------------------------------

@issue.route("/public-issue/<int:issue_id>")
def public_issue_detail(issue_id):

    issue_data = get_issue_by_id(
        issue_id
    )


    if not issue_data:

        flash(
            "Issue not found."
        )

        return redirect("/map")


    return render_template(
        "issue/public_issue_detail.html",
        issue=issue_data,
    )