from models.database import get_db_connection


# --------------------------------------------------
# CREATE NEW ISSUE
# --------------------------------------------------

def create_issue(
    user_id,
    category,
    title,
    description,
    image,
    latitude,
    longitude,
):

    conn = get_db_connection()

    conn.execute(
        """
        INSERT INTO issues (
            user_id,
            category,
            title,
            description,
            image,
            latitude,
            longitude
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            category,
            title,
            description,
            image,
            latitude,
            longitude,
        ),
    )

    conn.commit()
    conn.close()


# --------------------------------------------------
# GET CITIZEN'S ISSUES
# --------------------------------------------------

def get_user_issues(user_id):

    conn = get_db_connection()

    issues = conn.execute(
        """
        SELECT *
        FROM issues
        WHERE user_id = ?
        ORDER BY created_at DESC
        """,
        (user_id,),
    ).fetchall()

    conn.close()

    return issues


# --------------------------------------------------
# GET ONE ISSUE
# --------------------------------------------------

def get_issue_by_id(issue_id):

    conn = get_db_connection()

    issue = conn.execute(
        """
        SELECT
            issues.*,
            users.full_name
        FROM issues
        JOIN users
            ON issues.user_id = users.id
        WHERE issues.id = ?
        """,
        (issue_id,),
    ).fetchone()

    conn.close()

    return issue


# --------------------------------------------------
# GET ALL ISSUES
# --------------------------------------------------

def get_all_issues():

    conn = get_db_connection()

    issues = conn.execute(
        """
        SELECT
            issues.*,
            users.full_name
        FROM issues
        JOIN users
            ON issues.user_id = users.id
        ORDER BY issues.created_at DESC
        """
    ).fetchall()

    conn.close()

    return issues


# --------------------------------------------------
# UPDATE ISSUE STATUS
# --------------------------------------------------

def update_issue_status(issue_id, status):

    conn = get_db_connection()

    conn.execute(
        """
        UPDATE issues
        SET status = ?
        WHERE id = ?
        """,
        (
            status,
            issue_id,
        ),
    )

    conn.commit()
    conn.close()


# --------------------------------------------------
# GET ISSUE UPDATE HISTORY
# --------------------------------------------------

def get_issue_updates(issue_id):

    conn = get_db_connection()

    updates = conn.execute(
        """
        SELECT
            issue_updates.*,
            users.full_name
        FROM issue_updates
        JOIN users
            ON issue_updates.user_id = users.id
        WHERE issue_updates.issue_id = ?
        ORDER BY issue_updates.created_at DESC
        """,
        (issue_id,),
    ).fetchall()

    conn.close()

    return updates


# --------------------------------------------------
# ADD ISSUE UPDATE / COMMENT
# --------------------------------------------------

def add_issue_update(
    issue_id,
    user_id,
    status,
    comment,
):

    conn = get_db_connection()

    conn.execute(
        """
        INSERT INTO issue_updates (
            issue_id,
            user_id,
            status,
            comment
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            issue_id,
            user_id,
            status,
            comment,
        ),
    )

    conn.commit()
    conn.close()


# --------------------------------------------------
# GET ISSUES FOR PUBLIC MAP
# --------------------------------------------------

def get_map_issues():

    conn = get_db_connection()

    issues = conn.execute(
        """
        SELECT
            id,
            category,
            title,
            status,
            latitude,
            longitude
        FROM issues
        WHERE latitude IS NOT NULL
        AND longitude IS NOT NULL
        ORDER BY created_at DESC
        """
    ).fetchall()

    conn.close()

    return issues


# --------------------------------------------------
# CITIZEN DASHBOARD STATISTICS
# --------------------------------------------------

def get_user_issue_stats(user_id):

    conn = get_db_connection()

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
        WHERE user_id = ?
        """,
        (user_id,),
    ).fetchone()

    conn.close()

    return stats