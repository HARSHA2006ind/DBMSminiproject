from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector

app = Flask(__name__)
app.secret_key = "replace_with_any_secret"  # needed for flash messages

# configure DB connection (change user/password if needed)
db_config = {
    "host": "localhost",
    "user": "root",
    "password": "2211",
    "database": "payroll_db"
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

@app.route("/", methods=["GET", "POST"])
def index():
    conn = get_db_connection()
    cur = conn.cursor()

    # 🔍 if a search query is submitted
    if request.method == "POST":
        search_query = request.form.get("search")
        cur.execute("SELECT * FROM employees WHERE name LIKE %s OR designation LIKE %s",
                    (f"%{search_query}%", f"%{search_query}%"))
    else:
        cur.execute("SELECT * FROM employees")

    employees = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("index.html", employees=employees)

@app.route("/add", methods=["POST"])
def add():
    name = request.form.get("name")
    designation = request.form.get("designation")
    salary = request.form.get("salary")
    if not (name and designation and salary):
        flash("All fields are required.", "warning")
        return redirect(url_for("index"))
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO employees (name, designation, salary) VALUES (%s, %s, %s)",
                (name, designation, salary))
    conn.commit()
    cur.close()
    conn.close()
    flash("Employee added.", "success")
    return redirect(url_for("index"))

@app.route("/delete/<int:emp_id>", methods=["POST"])
def delete(emp_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM employees WHERE id = %s", (emp_id,))
    conn.commit()
    cur.close()
    conn.close()
    flash("Employee deleted.", "success")
    return redirect(url_for("index"))

@app.route("/edit/<int:emp_id>")
def edit(emp_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, designation, salary FROM employees WHERE id = %s", (emp_id,))
    emp = cur.fetchone()
    cur.close()
    conn.close()
    if not emp:
        flash("Employee not found.", "danger")
        return redirect(url_for("index"))
    return render_template("update.html", emp=emp)

@app.route("/update/<int:emp_id>", methods=["POST"])
def update(emp_id):
    name = request.form.get("name")
    designation = request.form.get("designation")
    salary = request.form.get("salary")
    if not (name and designation and salary):
        flash("All fields are required.", "warning")
        return redirect(url_for("edit", emp_id=emp_id))
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("UPDATE employees SET name=%s, designation=%s, salary=%s WHERE id=%s",
                (name, designation, salary, emp_id))
    conn.commit()
    cur.close()
    conn.close()
    flash("Employee updated.", "success")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
