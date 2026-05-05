from flask import Flask, render_template, request, redirect, url_for, session
import psycopg2
import json

app = Flask(__name__)
app.secret_key = "secret"

# DATABASE CONNECTION
conn = psycopg2.connect(
    host="localhost",
    port="2409",
    database="fieldproject",
    user="postgres",
    password="vaishnavi"
)

cursor = conn.cursor()

# ================= HOME =================
@app.route("/")
def start():
    return render_template("home.html")

@app.route("/home")
def home():
    return render_template("home.html")


# ================= LOGIN =================
@app.route("/login")
def login():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login_user():

    email = request.form["email"]
    password = request.form["password"]

    cursor.execute(
        "SELECT * FROM users WHERE email=%s AND password=%s",
        (email, password)
    )

    user = cursor.fetchone()

    if user:
        session["user_id"] = user[0]
        session["name"] = user[1]
        session["email"] = user[2]

        # update last login
        cursor.execute(
            "UPDATE users SET last_login = NOW() WHERE email=%s",
            (email,)
        )
        conn.commit()

        return redirect(url_for("stories"))
    else:
        return "Invalid Login"


# ================= SIGNUP =================
@app.route("/signup")
def signup():
    return render_template("signup.html")

@app.route("/signup", methods=["POST"])
def signup_user():

    name = request.form["name"]
    email = request.form["email"]
    password = request.form["password"]

    cursor.execute(
        "INSERT INTO users (name,email,password) VALUES (%s,%s,%s)",
        (name, email, password)
    )
    conn.commit()

    return redirect(url_for("login"))


# ================= STORIES =================
@app.route("/stories")
def stories():
    if "email" not in session:
        return redirect(url_for("login"))

    return render_template("stories.html", name=session["name"])


# ================= TRACK ACTIVITY =================
@app.route("/track", methods=["POST"])
def track():
    if "email" in session:
        data = json.loads(request.data)

        content_type = data["type"]
        content_name = data["name"]
        time_spent = data["time"]
        activity_date = data["date"]

        cursor.execute("""
            INSERT INTO user_activity (activity_id,user_id, content_type, content_name, time_spent,activity_date)
            VALUES (%s ,%s, %s, %s, %s, %s)
        """,(session["user_id"], content_type, content_name, time_spent,activity_date))

        conn.commit()

    return '', 204


# ================= PROFILE =================
@app.route("/profile")
def profile():
    if "email" not in session:
        return redirect(url_for("login"))

    # get activity data
    cursor.execute("""
        SELECT content_name, activity_date
        FROM user_activity
        WHERE user_id = %s
        ORDER BY activity_date DESC
    """, (session["user_id"],))

    data = cursor.fetchall()

    # total time
    cursor.execute("""
        SELECT SUM(time_spent)
        FROM user_activity
        WHERE user_id = %s
    """, (session["user_id"],))

    total_time = cursor.fetchone()[0]
    if total_time is None:
        total_time = 0

    # progress (assume 10 content)
    progress = (len(data) / 10) * 100

    return render_template(
        "profile.html",
        name=session["name"],
        email=session["email"],
        data=data,
        total_time=total_time,
        progress=progress
    )


# ================= OTHER PAGES =================
@app.route("/myth-fact")
def myth_fact():
    return render_template("myth-fact.html")

@app.route("/videos")
def videos():
    return render_template("videos.html")

@app.route("/dwarkaread")
def dwarka():
    return render_template("dwarkaread.html")

@app.route("/hamunaread")
def hanuman():
    return render_template("hamunaread.html")

@app.route("/mahabharatread")
def mahabharat():
    return render_template("mahabharatread.html")

@app.route("/saraswatiread")
def saraswati():
    return render_template("saraswatiread.html")

@app.route("/samudramanthan")
def samudramanthan():
    return render_template("samudramanthan.html")

@app.route("/vimansread")
def vimans():
    return render_template("vimansread.html")

@app.route("/ramseturead")
def ramsetu():
    return render_template("ramseturead.html")


# ================= LOGOUT =================
@app.route("/logout")
def logout():
    session.clear()
    return render_template("logout.html")


# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)
