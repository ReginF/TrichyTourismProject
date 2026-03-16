from flask import Flask, render_template, request, redirect, session
import sqlite3

from data import places, facilities_data, travel_data
from database import get_db, create_tables

app = Flask(__name__)
app.secret_key = "tourism_secret"

create_tables()


# ---------------- HOME ---------------- #

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/home")
def home():
    return render_template("home.html")


# ---------------- INFORMATION ---------------- #

@app.route("/information")
def information():
    return render_template("information.html", places=places)


@app.route("/place/<key>")
def place_detail(key):

    place = places.get(key)

    if not place:
        return "Place not found"

    return render_template("place_detail.html", place=place)


# ---------------- FACILITIES ---------------- #

@app.route("/facilities")
def facilities():
    return render_template("facilities.html", places=places)


@app.route("/facilities/<key>")
def facilities_detail(key):

    facility = facilities_data.get(key)

    if not facility:
        return "Data not available"

    return render_template(
        "facilities.html",
        places=places,
        hotels=facility["hotels"],
        hospitals=facility["hospitals"]
    )


# ---------------- TRAVEL ROUTE ---------------- #

@app.route("/travel_route")
def travel_route():

    first_place = list(travel_data.keys())[0]
    place = travel_data[first_place]

    return render_template(
        "travel_route.html",
        places=travel_data,
        place=place,
        active_key=first_place
    )


@app.route("/travel_route/<key>")
def travel_route_place(key):

    place = travel_data.get(key)

    if not place:
        return "Place not found"

    return render_template(
        "travel_route.html",
        places=travel_data,
        place=place,
        active_key=key
    )


# ---------------- LOGIN ---------------- #

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email,password)
        )

        user = cur.fetchone()
        conn.close()

        if user:

            session["user"] = user["name"]
            session["role"] = user["role"]

            if user["role"] == "admin":
                return redirect("/admin")

            return redirect("/")

        else:
            return "Invalid Login"

    return render_template("login.html")


# ---------------- SIGNUP ---------------- #

@app.route("/signup", methods=["GET","POST"])
def signup():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        role = "user"

        if email == "admin@gmail.com":
            role = "admin"

        conn = get_db()
        cur = conn.cursor()

        try:
            cur.execute(
                "INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                (name,email,password,role)
            )

            conn.commit()

        except sqlite3.IntegrityError:
            conn.close()
            return "User already exists"

        conn.close()

        return redirect("/login")

    return render_template("signup.html")


# ---------------- USER LOGIN ---------------- #

@app.route("/login_user", methods=["POST"])
def login_user():

    email = request.form["email"]
    password = request.form["password"]

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (email, password)
    )

    user = cursor.fetchone()
    conn.close()

    if user:

        session["user"] = user["name"]
        session["role"] = user["role"]

        if user["role"] == "admin":
            return redirect("/admin")

        return redirect("/home")

    return "Create Account Then Login"


# ---------------- GUEST ---------------- #

@app.route("/guest")
def guest():

    session["user"] = "Guest"
    session["role"] = "guest"

    return redirect("/home")


# ---------------- CONTACT ---------------- #

@app.route("/contact")
def contact():
    return render_template("contact.html")


# ---------------- FEEDBACK ---------------- #

@app.route("/submit_feedback", methods=["POST"])
def submit_feedback():

    name = request.form["name"]
    email = request.form["email"]
    rating = request.form["rating"]
    message = request.form["message"]

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO feedback(name,email,rating,message) VALUES(?,?,?,?)",
        (name, email, rating, message)
    )

    conn.commit()
    conn.close()

    return redirect("/contact")


# ---------------- ADMIN ---------------- #

@app.route("/admin")
def admin():

    if session.get("role") != "admin":
        return "Access Denied"

    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM feedback")

    data = cur.fetchall()

    conn.close()

    return render_template("admin.html", feedback=data)
# ---------------- LOGOUT ---------------- #

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ---------------- RUN ---------------- #

if __name__ == "__main__":
    app.run(debug=True)