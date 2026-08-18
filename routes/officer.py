import sqlite3

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    session,
    flash,
)


# --------------------------------------------------
# OFFICER BLUEPRINT
# --------------------------------------------------

officer = Blueprint("officer", __name__)


# --------------------------------------------------
# DATABASE
# --------------------------------------------------

DATABASE = "database/fixmyward.db"


def get_db():

    conn = sqlite3.connect(DATABASE)

    conn.row_factory = sqlite3.Row

    return conn


# --------------------------------------------------
# OFFICER LOGIN CHECK
# --------------------------------------------------

def officer_required():

    if "user_id" not in session:
        return False

    if session.get("role") != "officer":
        return False

    return True


# --------------------------------------------------
# OFFICER DASHBOARD
# --------------------------------------------------

@officer.route("/officer/dashboard")
def dashboard():

    if not officer_required():
        return redirect("/login")


    conn = get_db()


    # ----------------------------------------------
    # GET ALL ISSUES WITH CITIZEN NAME
    # ----------------------------------------------

    issues = conn.execute(
        """
        SELECT
            issues.*,
            users.full_name
        FROM issues

        LEFT JOIN users
            ON issues.user_id = users.id

        ORDER BY issues.created_at DESC
        """
    ).fetchall()


    # ----------------------------------------------
    # GET STATISTICS
    # ----------------------------------------------

    stats = conn.execute(
        """
        SELECT

            COUNT(*) AS total,

            SUM(
                CASE
                    WHEN status = 'Pending'
                    THEN 1
                    ELSE 0
                END
            ) AS pending,

            SUM(
                CASE
                    WHEN status = 'In Progress'
                    THEN 1
                    ELSE 0
                END
            ) AS in_progress,

            SUM(
                CASE
                    WHEN status = 'Resolved'
                    THEN 1
                    ELSE 0
                END
            ) AS resolved

        FROM issues
        """
    ).fetchone()


    conn.close()


    return render_template(
        "officer/dashboard.html",
        issues=issues,
        stats=stats
    )


# --------------------------------------------------
# OFFICER ISSUE DETAILS
# --------------------------------------------------

@officer.route(
    "/officer/issue/<int:issue_id>",
    methods=["GET", "POST"]
)
def issue_detail(issue_id):

    if not officer_required():
        return redirect("/login")


    conn = get_db()


    # ----------------------------------------------
    # CHECK WHETHER ISSUE EXISTS
    # ----------------------------------------------

    issue = conn.execute(
        """
        SELECT
            issues.*,
            users.full_name
        FROM issues

        LEFT JOIN users
            ON issues.user_id = users.id

        WHERE issues.id = ?
        """,
        (issue_id,)
    ).fetchone()


    if not issue:

        conn.close()

        flash("Issue not found.")

        return redirect("/officer/dashboard")


    # ----------------------------------------------
    # UPDATE ISSUE
    # ----------------------------------------------

    if request.method == "POST":

        status = request.form.get("status")

        comment = request.form.get(
            "comment",
            ""
        ).strip()


        # ------------------------------------------
        # VALIDATE STATUS
        # ------------------------------------------

        allowed_statuses = [
            "Pending",
            "In Progress",
            "Resolved"
        ]


        if status not in allowed_statuses:

            conn.close()

            flash("Invalid issue status.")

            return redirect(
                f"/officer/issue/{issue_id}"
            )


        # ------------------------------------------
        # UPDATE ISSUE STATUS
        # ------------------------------------------

        conn.execute(
            """
            UPDATE issues

            SET status = ?

            WHERE id = ?
            """,
            (
                status,
                issue_id
            )
        )


        # ------------------------------------------
        # SAVE UPDATE HISTORY
        # ------------------------------------------

        conn.execute(
            """
            INSERT INTO issue_updates
            (
                issue_id,
                user_id,
                status,
                comment,
                created_at
            )

            VALUES
            (
                ?,
                ?,
                ?,
                ?,
                CURRENT_TIMESTAMP
            )
            """,
            (
                issue_id,
                session["user_id"],
                status,
                comment
            )
        )


        conn.commit()

        conn.close()


        flash(
            "Issue status updated successfully!"
        )


        return redirect(
            f"/officer/issue/{issue_id}"
        )


    # ----------------------------------------------
    # GET UPDATE HISTORY
    # ----------------------------------------------

    updates = conn.execute(
        """
        SELECT

            issue_updates.*,

            users.full_name

        FROM issue_updates

        LEFT JOIN users
            ON issue_updates.user_id = users.id

        WHERE issue_updates.issue_id = ?

        ORDER BY
            issue_updates.created_at DESC
        """,
        (issue_id,)
    ).fetchall()


    conn.close()


    return render_template(
        "officer/issue_detail.html",

        issue=issue,

        updates=updates
    )