from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    session,
    flash,
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash,
)

from sqlite3 import IntegrityError

from models.user import (
    create_user,
    get_user_by_email,
)


auth = Blueprint("auth", __name__)


# ==================================================
# LOGIN
# ==================================================

@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email")
        password = request.form.get("password")

        user = get_user_by_email(email)

        # Check login details
        if user and check_password_hash(
            user["password"],
            password
        ):

            # Store user information in session
            session["user_id"] = user["id"]
            session["user_name"] = user["full_name"]
            session["role"] = user["role"]


            # ------------------------------------------
            # REDIRECT BASED ON USER ROLE
            # ------------------------------------------

            if user["role"] == "admin":

                return redirect("/admin/dashboard")


            elif user["role"] == "officer":

                return redirect("/officer/dashboard")


            elif user["role"] == "citizen":

                return redirect("/dashboard")


            # Unknown role
            else:

                session.clear()

                flash("Invalid user role.")

                return redirect("/login")


        # Invalid login
        flash("Invalid email or password.")


    return render_template("auth/login.html")


# ==================================================
# REGISTER
# ==================================================

@auth.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        full_name = request.form.get("full_name")
        email = request.form.get("email")
        password = request.form.get("password")


        # Generate secure password hash
        hashed_password = generate_password_hash(password)


        try:

            create_user(
                full_name,
                email,
                hashed_password,
            )

            flash(
                "Registration successful! Please login."
            )

            return redirect("/login")


        except IntegrityError:

            flash("Email already exists.")


    return render_template(
        "auth/register.html"
    )


# ==================================================
# LOGOUT
# ==================================================

@auth.route("/logout")
def logout():

    # Clear all session data
    session.clear()

    return redirect("/")