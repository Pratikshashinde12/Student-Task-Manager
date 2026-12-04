from functools import wraps
import os
from flask import Flask, request, render_template, redirect, session, url_for
from werkzeug.security import check_password_hash
from db_config import get_database_connection

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "change-this-secret-key-in-production")


def login_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)
    return wrapped_view


def _verify_password(stored_password, entered_password):
    if not stored_password:
        return False
    if stored_password.startswith(("scrypt:", "pbkdf2:")):
        return check_password_hash(stored_password, entered_password)
    return stored_password == entered_password


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("home"))

    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            error = "Please enter both username and password."
        else:
            connection = get_database_connection()
            cursor = connection.cursor(dictionary=True)
            try:
                cursor.execute("SELECT * FROM users WHERE username = %s LIMIT 1", (username,))
                user = cursor.fetchone()
            finally:
                cursor.close()
                connection.close()

            if user and _verify_password(user.get("password"), password):
                session.clear()
                session["user_id"] = user.get("user_id") or user.get("id")
                session["username"] = user.get("username")
                session["full_name"] = user.get("full_name") or user.get("username")
                return redirect(url_for("home"))

            error = "Invalid Username or Password"

    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
@login_required
def home():
    connection = get_database_connection()
    cursor = connection.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM tasks")
        total_tasks = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM attendance")
        total_attendance = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM student_tasks")
        total_assignments = cursor.fetchone()[0]
    finally:
        cursor.close()
        connection.close()

    return render_template(
        "index.html",
        total_students=total_students,
        total_tasks=total_tasks,
        total_attendance=total_attendance,
        total_assignments=total_assignments,
    )


@app.route('/add_student/', methods=['GET', 'POST'])
def add_student(): 
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_no']
        email = request.form['email']
        course_name = request.form['course_name']

        connection = get_database_connection()
        cursor = connection.cursor()
        
        query = """
            INSERT INTO students
            (first_name, last_name, gender, mobile_number, email, course_name, admission_date)
            values (%s, %s, %s, %s, %s, %s, CURDATE())
        """
    
        cursor.execute(query, (first_name, last_name, gender, mobile_number, email, course_name))
        connection.commit()
        
        cursor.close()
        connection.close()
        
        return redirect('/students')

    return render_template('add_student.html')

# All Students Page
@app.route('/students')
def students():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)
    
    query = "SELECT * FROM students"
    cursor.execute(query)
    student_list = cursor.fetchall()
    
    cursor.close()
    connection.close()

    return render_template('students.html', students=student_list)

#Edit Student Page
@app.route('/edit_student/<int:student_id>/', methods=['GET', 'POST'])
def edit_student(student_id):
    # Get database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    # Check form submission
    if request.method == 'POST':

        # Get form data
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

        # SQL update query
        query = """
            UPDATE students
            SET first_name=%s, last_name=%s, gender=%s, mobile_number=%s, email=%s, course_name=%s
            WHERE student_id=%s
        """

        # Execute query
        cursor.execute(query, (first_name, last_name, gender, mobile_number, email, course_name, student_id))

        # Save Changes
        connection.commit()

        #Close connection
        cursor.close()
        connection.close()

        return redirect('/students')

    #Fetch existing student data

    query = """
        SELECT * FROM students WHERE student_id=%s
    """

    # Execute query
    cursor.execute( query, (student_id,))

    # Fetche single student record
    student = cursor.fetchone()

    cursor.close()
    connection.close()

    return render_template('edit_student.html', student=student)

  # Delete student
@app.route('/delete_student/<int:student_id>/')
def delete_student(student_id):

    #Create database connection

    connection = get_database_connection()

    #Create cursor object
    cursor = connection.cursor()

    #SQL delete query
    query = "DELETE FROM students WHERE student_id=%s"

    # Execute query
    cursor.execute(query, (student_id,))

    # Save changes
    connection.commit()

    # Close connection
    cursor.close()
    connection.close()

    # Redirect to students page
    return redirect('/students')

# Attendance Page
@app.route('/attendance', methods=['GET', 'POST'])
def attendance():
    # Get database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    # Save attendance details from the attendance form
    if request.method == 'POST':
        # Get form data
        student_id = request.form['student_id']
        attendance_date = request.form['attendance_date']
        attendance_status = request.form['attendance_status']
        remarks = request.form['remarks']

        # SQL insert query
        query = """
            INSERT INTO attendance (student_id, attendance_date, attendance_status, remarks)
            VALUES (%s, %s, %s, %s)
        """

        # Execute query
        cursor.execute(query, (student_id, attendance_date, attendance_status, remarks))

        # Save changes
        connection.commit()

        # Redirect to attendance page
        return redirect('/attendance')

    # Fetch all students
    query = """
    SELECT * FROM students
    ORDER BY first_name ASC
   """
    cursor.execute(query)

    #Fetch students
    students = cursor.fetchall()

    # close connection
    cursor.close()
    connection.close()

    # Load page
    return render_template('attendance.html', students=students)

# Attendance report page
@app.route('/attendance_report')
def attendance_report():
    # Get database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    # SQL query with inner join
    query = """
        SELECT attendance.attendance_id,
        attendance.attendance_date,
        attendance.attendance_status,
        attendance.remarks,

        students.first_name,
        students.last_name,
        students.course_name

        FROM attendance
        INNER JOIN students
            ON attendance.student_id = students.student_id
        
        ORDER BY attendance.attendance_id DESC
    """

    # Execute query
    cursor.execute(query)

    # Fetch all attendance records
    attendance_list = cursor.fetchall()

    # Close connection
    cursor.close()
    connection.close()

    # Load page
    return render_template('attendance_report.html', attendance_records=attendance_list)



    #Add Task Page
@app.route('/add_task', methods=['GET', 'POST'])
def add_task():

    connection = get_database_connection()
    cursor = connection.cursor()

    if request.method == 'POST':
        task_name = request.form['task_name']
        task_description = request.form['task_description']
        maximum_marks = request.form['maximum_marks']
        due_date = request.form['due_date']


        query = """
            INSERT INTO tasks (task_name, task_description, maximum_marks, due_date)
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(query, (task_name, task_description, maximum_marks, due_date))
        connection.commit()

        cursor.close()
        connection.close()

        return redirect('/tasks')

    cursor.close()
    connection.close()

    return render_template('add_task.html')


    #Task Management Page
@app.route('/tasks')
def tasks():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM tasks"
    cursor.execute(query)
    task_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('tasks.html', tasks=task_list)

    #Assign task to student page

@app.route('/assign_task', methods=['GET', 'POST'])
def assign_task():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':
        student_id = request.form['student_id']
        task_id = request.form['task_id']
        submission_status = request.form['submission_status']
        marks_obtained = request.form['marks_obtained']
        submission_date = request.form['submission_date']
        remarks = request.form['remarks']

        query = """
            INSERT INTO student_tasks (student_id, task_id, submission_status, marks_obtained, submission_date, remarks)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        cursor.execute(query, (student_id, task_id, submission_status, marks_obtained, submission_date, remarks))
        connection.commit()

        cursor.close()
        connection.close()

        return redirect('/assign_task')

    # Fetch all students and tasks for the dropdowns
    cursor.execute("""SELECT * FROM students
        ORDER BY first_name ASC""")
    students = cursor.fetchall()

    cursor.execute("""SELECT * FROM tasks
        ORDER BY task_name ASC""")
    tasks_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('assign_task.html', students=students, tasks=tasks_list)

# Students Task Report Page

@app.route('/student_tasks')
def student_tasks():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
        student_tasks.student_task_id,
        student_tasks.submission_status,
        student_tasks.marks_obtained,
        student_tasks.submission_date,
        student_tasks.remarks,
        students.first_name,
        students.last_name,
        tasks.task_name,
        tasks.maximum_marks
        FROM student_tasks
        INNER JOIN students ON student_tasks.student_id = students.student_id
        INNER JOIN tasks ON student_tasks.task_id = tasks.task_id
        ORDER BY student_tasks.student_task_id DESC
    """

    cursor.execute(query)
    tasks_records = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('student_tasks.html', student_tasks=tasks_records)


# Attendance Summary Page
@app.route('/attendance_summary')
def attendance_summary():

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
        attendance_date,
        COUNT(attendance.attendance_id) AS total_attendance,
        SUM(CASE WHEN attendance.attendance_status = 'Present' THEN 1 ELSE 0 END) AS total_present,
        SUM(CASE WHEN attendance.attendance_status = 'Absent' THEN 1 ELSE 0 END) AS total_absent,
        SUM(CASE WHEN attendance.attendance_status = 'Leave' THEN 1 ELSE 0 END) AS total_late
        FROM attendance
        GROUP BY attendance_date
        ORDER BY attendance_date DESC
    """

    cursor.execute(query)
    attendance_summary_records = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('attendance_summary.html', attendance_summary_records=attendance_summary_records)


# Performance Summary Page
@app.route('/performance_report')
def performance_report():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            students.student_id,
            students.first_name,
            students.last_name,
            students.course_name,
            COUNT(student_tasks.student_task_id) AS total_tasks,
            COALESCE(SUM(student_tasks.marks_obtained), 0) AS total_marks,
            COALESCE(AVG(student_tasks.marks_obtained), 0) AS average_marks,
            COALESCE(
                SUM(CASE WHEN student_tasks.submission_status = 'Submitted' THEN 1 ELSE 0 END),
                0
            ) AS submitted_tasks
        FROM students
        LEFT JOIN student_tasks ON students.student_id = student_tasks.student_id
        GROUP BY
            students.student_id,
            students.first_name,
            students.last_name,
            students.course_name
        ORDER BY total_marks DESC
    """

    cursor.execute(query)
    performance_records = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('performance_report.html', performance_records=performance_records)



if __name__ == '__main__':
    app.run(debug=True)