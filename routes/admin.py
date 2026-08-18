import sqlite3

from flask import (
    Blueprint,
    render_template,
    redirect,
    session,
    request,
    flash,
)


# --------------------------------------------------
# ADMIN BLUEPRINT
# --------------------------------------------------

admin = Blueprint("admin", __name__)


# --------------------------------------------------
# DATABASE
# --------------------------------------------------

DATABASE = "database/fixmyward.db"


def get_db():

    conn = sqlite3.connect(DATABASE)

    conn.row_factory = sqlite3.Row

    return conn


# --------------------------------------------------
# ADMIN LOGIN CHECK
# --------------------------------------------------

def admin_required():

    if "user_id" not in session:
        return False

    if session.get("role") != "admin":
        return False

    return True


# --------------------------------------------------
# ADMIN DASHBOARD
# --------------------------------------------------

@admin.route("/admin/dashboard")
def dashboard():

    if not admin_required():
        return redirect("/login")


    conn = get_db()


    # --------------------------------------------------
    # BASIC STATISTICS
    # --------------------------------------------------

    total_users = conn.execute(
        """
        SELECT COUNT(*) AS total
        FROM users
        """
    ).fetchone()["total"]


    total_issues = conn.execute(
        """
        SELECT COUNT(*) AS total
        FROM issues
        """
    ).fetchone()["total"]


    pending = conn.execute(
        """
        SELECT COUNT(*) AS total
        FROM issues
        WHERE status = 'Pending'
        """
    ).fetchone()["total"]


    in_progress = conn.execute(
        """
        SELECT COUNT(*) AS total
        FROM issues
        WHERE status = 'In Progress'
        """
    ).fetchone()["total"]


    resolved = conn.execute(
        """
        SELECT COUNT(*) AS total
        FROM issues
        WHERE status = 'Resolved'
        """
    ).fetchone()["total"]


    # --------------------------------------------------
    # CATEGORY STATISTICS
    # --------------------------------------------------

    category_rows = conn.execute(
        """
        SELECT
            category,
            COUNT(*) AS total
        FROM issues
        GROUP BY category
        ORDER BY total DESC
        """
    ).fetchall()


    category_labels = [
        row["category"]
        for row in category_rows
    ]


    category_values = [
        row["total"]
        for row in category_rows
    ]


    # --------------------------------------------------
    # ISSUE FILTER
    # --------------------------------------------------

    selected_status = request.args.get(
        "status",
        "All"
    )


    # --------------------------------------------------
    # GET ISSUES
    # --------------------------------------------------

    if selected_status in [
        "Pending",
        "In Progress",
        "Resolved"
    ]:

        issues = conn.execute(
            """
            SELECT
                issues.*,
                users.full_name AS citizen_name
            FROM issues

            LEFT JOIN users
                ON issues.user_id = users.id

            WHERE issues.status = ?

            ORDER BY issues.created_at DESC
            """,
            (selected_status,)
        ).fetchall()

    else:

        selected_status = "All"

        issues = conn.execute(
            """
            SELECT
                issues.*,
                users.full_name AS citizen_name
            FROM issues

            LEFT JOIN users
                ON issues.user_id = users.id

            ORDER BY issues.created_at DESC
            """
        ).fetchall()


    conn.close()


    return render_template(
        "admin/dashboard.html",

        total_users=total_users,
        total_issues=total_issues,

        pending=pending,
        in_progress=in_progress,
        resolved=resolved,

        issues=issues,

        selected_status=selected_status,

        category_labels=category_labels,
        category_values=category_values
    )


# --------------------------------------------------
# ADMIN ISSUE DETAILS
# --------------------------------------------------

@admin.route(
    "/admin/issue/<int:issue_id>",
    methods=["GET"]
)
def issue_detail(issue_id):

    if not admin_required():
        return redirect("/login")


    conn = get_db()


    # --------------------------------------------------
    # GET ISSUE
    # --------------------------------------------------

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


    # --------------------------------------------------
    # ISSUE NOT FOUND
    # --------------------------------------------------

    if not issue:

        conn.close()

        flash("Issue not found.")

        return redirect("/admin/dashboard")


    # --------------------------------------------------
    # GET UPDATE HISTORY
    # --------------------------------------------------

    updates = conn.execute(
        """
        SELECT
            issue_updates.*,
            users.full_name
        FROM issue_updates

        LEFT JOIN users
            ON issue_updates.user_id = users.id

        WHERE issue_updates.issue_id = ?

        ORDER BY issue_updates.created_at DESC
        """,
        (issue_id,)
    ).fetchall()


    conn.close()


    return render_template(
        "admin/issue_detail.html",

        issue=issue,

        updates=updates
    )


# --------------------------------------------------
# ADMIN USERS
# --------------------------------------------------

@admin.route("/admin/users")
def users():

    if not admin_required():
        return redirect("/login")


    conn = get_db()


    users = conn.execute(
        """
        SELECT
            id,
            full_name,
            email,
            role
        FROM users
        ORDER BY id DESC
        """
    ).fetchall()


    conn.close()


    return render_template(
        "admin/users.html",
        users=users
    )