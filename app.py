from flask import Flask, render_template

from routes.auth import auth
from routes.issue import issue
from routes.officer import officer
from routes.admin import admin
from routes.about import about


# --------------------------------------------------
# CREATE FLASK APP
# --------------------------------------------------

app = Flask(__name__)


# --------------------------------------------------
# SECRET KEY
# --------------------------------------------------

app.secret_key = "fixmyward-secret-key"


# --------------------------------------------------
# REGISTER BLUEPRINTS
# --------------------------------------------------

app.register_blueprint(auth)
app.register_blueprint(issue)
app.register_blueprint(officer)
app.register_blueprint(admin)
app.register_blueprint(about)


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():

    return render_template("index.html")


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    app.run(
        debug=True
    )