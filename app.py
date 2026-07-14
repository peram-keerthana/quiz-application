from flask import Flask, render_template, request, session, redirect, url_for, Response
import sqlite3
import csv
import io

app = Flask(__name__)
app.secret_key = "quiz_secret_key"
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Scores table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS scores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        score INTEGER
    )
    """)

    # Questions table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        question TEXT,
        option1 TEXT,
        option2 TEXT,
        option3 TEXT,
        option4 TEXT,
        answer TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()
questions = [
    {
        "question": "Python is a ______?",
        "options": [
            "Programming Language",
            "Database",
            "Browser",
            "Operating System"
        ],
        "answer": "Programming Language"
    },
    {
        "question": "HTML stands for?",
        "options": [
            "Hyper Text Markup Language",
            "High Text Machine Language",
            "Home Tool Markup Language",
            "Hyper Transfer Markup Language"
        ],
        "answer": "Hyper Text Markup Language"
    },
    {
        "question": "Flask is written in?",
        "options": [
            "Java",
            "Python",
            "C++",
            "PHP"
        ],
        "answer": "Python"
    }
]

@app.route("/")
def index():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    session["username"] = username
    return render_template("home.html", username=username)
@app.route("/quiz")
def quiz():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM questions")

    data = cursor.fetchall()

    conn.close()


    questions = []

    for row in data:

        questions.append({
            "question": row[1],
            "options": [
                row[2],
                row[3],
                row[4],
                row[5]
            ],
            "answer": row[6]
        })


    return render_template(
        "quiz.html",
        questions=questions
    )
@app.route("/result", methods=["POST"])
def result():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM questions")

    data = cursor.fetchall()

    conn.close()


    questions = []

    for row in data:

        questions.append({
            "question": row[1],
            "answer": row[6]
        })


    score = 0


    for i, question in enumerate(questions):

        user_answer = request.form.get(f"q{i}")

        if user_answer == question["answer"]:
            score += 1



    username = session["username"]


    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()


    cursor.execute(
        "INSERT INTO scores(username,score) VALUES(?,?)",
        (username,score)
    )


    conn.commit()
    conn.close()


    return render_template(
        "result.html",
        score=score,
        total=len(questions)
    )
@app.route("/scoreboard")
def scoreboard():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT username, score FROM scores ORDER BY score DESC")

    scores = cursor.fetchall()

    conn.close()

    return render_template("scoreboard.html", scores=scores)
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("index"))
@app.route("/admin")
def admin():
    return render_template("admin_login.html")
@app.route("/admin_login", methods=["POST"])
def admin_login():

    username = request.form["username"]
    password = request.form["password"]

    if username == "admin" and password == "admin123":
        return redirect(url_for("admin_dashboard"))

    return "<h2>Invalid Username or Password</h2>"
@app.route("/admin_dashboard")
def admin_dashboard():
    return render_template("admin.html")
@app.route("/add_question")
def add_question():
    return render_template("add_question.html")
@app.route("/save_question", methods=["POST"])
def save_question():

    question = request.form["question"]
    option1 = request.form["option1"]
    option2 = request.form["option2"]
    option3 = request.form["option3"]
    option4 = request.form["option4"]
    answer = request.form["answer"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO questions
    (question, option1, option2, option3, option4, answer)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (question, option1, option2, option3, option4, answer))

    conn.commit()
    conn.close()

    return "<h2>Question Added Successfully!</h2><br><a href='/admin'>Back to Admin</a>"
@app.route("/view_questions")
def view_questions():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM questions")

    questions = cursor.fetchall()

    conn.close()

    return render_template(
        "view_questions.html",
        questions=questions
    )
@app.route("/dashboard")
def dashboard():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()


    # Total users
    cursor.execute(
        "SELECT COUNT(DISTINCT username) FROM scores"
    )

    total_users = cursor.fetchone()[0]


    # Total quizzes attempted
    cursor.execute(
        "SELECT COUNT(*) FROM scores"
    )

    total_quizzes = cursor.fetchone()[0]


    # Highest score
    cursor.execute(
        "SELECT MAX(score) FROM scores"
    )

    highest_score = cursor.fetchone()[0]


    # Average score
    cursor.execute(
        "SELECT AVG(score) FROM scores"
    )

    average_score = cursor.fetchone()[0]


    conn.close()


    return render_template(
        "dashboard.html",
        total_users=total_users,
        total_quizzes=total_quizzes,
        highest_score=highest_score,
        average_score=average_score
    )
@app.route("/export")
def export():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT username, score FROM scores"
    )

    scores = cursor.fetchall()

    conn.close()


    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow(
        ["Username", "Score"]
    )


    for row in scores:
        writer.writerow(row)


    response = Response(
        output.getvalue(),
        mimetype="text/csv"
    )


    response.headers["Content-Disposition"] = (
        "attachment; filename=scores.csv"
    )


    return response
@app.route("/edit_question/<int:id>")
def edit_question(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM questions WHERE id=?",
        (id,)
    )

    question = cursor.fetchone()
    print(question)
    conn.close()

    return render_template(
        "edit_question.html",
        question=question
    )
@app.route("/update_question/<int:id>", methods=["POST"])
def update_question(id):

    question = request.form["question"]
    option1 = request.form["option1"]
    option2 = request.form["option2"]
    option3 = request.form["option3"]
    option4 = request.form["option4"]
    answer = request.form["answer"]


    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()


    cursor.execute("""
    UPDATE questions
    SET question=?,
        option1=?,
        option2=?,
        option3=?,
        option4=?,
        answer=?
    WHERE id=?
    """,
    (
        question,
        option1,
        option2,
        option3,
        option4,
        answer,
        id
    ))


    conn.commit()
    conn.close()


    return redirect(url_for("view_questions"))
@app.route("/delete_question/<int:id>")
def delete_question(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM questions WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("view_questions"))

if __name__ == "__main__":
    app.run(debug=True)







    