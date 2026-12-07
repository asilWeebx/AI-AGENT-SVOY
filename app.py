import os
from flask import Flask, render_template_string, request, redirect, jsonify

app = Flask(__name__)

students = []
next_id = 1  # Initialize next_id to 1

PAGE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Student Grade Manager</title>
</head>
<body>
    <h1>Enter Student Grade</h1>
    {% if error %}<p style="color:red">{{ error }}</p>{% endif %}
    <form method="post">
        <label for="name">Name:</label>
        <input type="text" id="name" name="name" required>
        <br>
        <label for="grade">Grade:</label>
        <input type="number" id="grade" name="grade" required>
        <br>
        <button type="submit">Submit</button>
    </form>
    <h2>Student Records</h2>
    <table>
        <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Grade</th>
            <th>Delete</th>
        </tr>
        {% for student in students %}
        <tr>
            <td>{{ student.id }}</td>
            <td>{{ student.name }}</td>
            <td>{{ student.grade }}</td>
            <td><form method="post" action="/delete/{{ student.id }}">
                <input type="hidden" name="student_id" value="{{ student.id }}">
                <button type="submit">Delete</button>
            </form></td>
        </tr>
        {% endfor %}
    </table>
    <h2>Average Grade</h2>
    {% if students %}
        <p>Average Grade: {{ average_grade }}</p>
    {% else %}
        <p>No students registered.</p>
    {% endif %}
    <h2>Highest Grade</h2>
    {% if students %}
        <p>Highest Grade: {{ top_student.name }} ({{ top_student.grade }})</p>
    {% else %}
        <p>No students registered.</p>
    {% endif %}
    <h2>Number of Students</h2>
    <p>Number of Students: {{ number_of_students }}</p>
    <h2>Passed Students</h2>
    <ul>
        {% for student in passed_students %}
        <li>{{ student.name }} ({{ student.grade }})</li>
        {% endfor %}
    </ul>
    <h2>Failed Students</h2>
    <ul>
        {% for student in failed_students %}
        <li>{{ student.name }} ({{ student.grade }})</li>
        {% endfor %}
    </ul>
</body>
</html>
'''

def calculate_average(grades):
    if not grades:
        return 0
    return sum(grades) / len(grades)

def get_highest_grade(grades):
    if not grades:
        return 0
    return max(grades)

def is_valid_grade(grade):
    return isinstance(grade, int) and 0 <= grade <= 100

def get_status(grade):
    if is_valid_grade(grade):
        return "Passed" if grade >= 60 else "Failed"
    return "Invalid Grade"

def get_average(students):
    if students:
        average_grade = sum(student['grade'] for student in students) / len(students)
        return round(average_grade, 2)
    else:
        return None

def get_top_student(students):
    if students:
        return max(students, key=lambda x: x['grade'])
    else:
        return None

def count_students(students):
    return len(students)

def get_passed_students(students):
    return [student for student in students if get_status(student['grade']) == 'Passed']

def get_failed_students(students):
    return [student for student in students if get_status(student['grade']) == 'Failed']

def render_page(error=None):
    return render_template_string(PAGE, students=students, average_grade=get_average(students), top_student=get_top_student(students), number_of_students=count_students(students), passed_students=get_passed_students(students), failed_students=get_failed_students(students), error=error)

@app.route('/', methods=['GET', 'POST'])
def index():
    global next_id
    if request.method == 'POST':
        name = request.form['name'].strip()
        grade = request.form['grade']
        try:
            grade = int(grade)
            if not name:
                return render_page("Name is required.")
            elif grade < 0 or grade > 100:
                return render_page("Grade must be between 0 and 100.")
            else:
                student_id = next_id
                next_id += 1
                students.append({'id': student_id, 'name': name, 'grade': grade})
                return redirect('/')
        except ValueError:
            return render_page("Invalid grade.")
    else:
        return render_page()

@app.route('/delete/<int:student_id>', methods=['POST'])
def delete_student(student_id):
    global students
    students = [student for student in students if student['id'] != student_id]
    return redirect('/')

@app.route('/api/students', methods=['GET'])
def api_students():
    return jsonify(students)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, use_reloader=True)
