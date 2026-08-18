from flask import Blueprint, render_template


# --------------------------------------------------
# ABOUT BLUEPRINT
# --------------------------------------------------

about = Blueprint("about", __name__)


# --------------------------------------------------
# ABOUT PAGE
# --------------------------------------------------

@about.route("/about", endpoint="page")
def about_page():

    return render_template("about.html")