import sys
from flask import Flask, render_template_string, request, redirect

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
        <p>Highest Grade: {{ highest_grade }}</p>
    {% else %}
        <p>No students registered.</p>
    {% endif %}
    <h2>Number of Students</h2>
    <p>Number of Students: {{ number_of_students }}</p>
</body>
</html>
'''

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

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        name = request.form['name'].strip()
        grade = request.form['grade']
        try:
            grade = int(grade)
            if not name or not grade:
                return render_template_string(PAGE, students=students, average_grade=None, highest_grade=None, number_of_students=None, error="Name and grade are required.")
            elif grade < 0 or grade > 100:
                return render_template_string(PAGE, students=students, average_grade=None, highest_grade=None, number_of_students=None, error="Grade must be between 0 and 100.")
            else:
                student_id = next_id
                next_id += 1
                students.append({'id': student_id, 'name': name, 'grade': grade})
                return redirect('/')
        except ValueError:
            return render_template_string(PAGE, students=students, average_grade=None, highest_grade=None, number_of_students=None, error="Invalid grade.")
    else:
        return render_template_string(PAGE, students=students, average_grade=None, highest_grade=None, number_of_students=None, error=None)

@app.route('/delete/<int:student_id>')
def delete_student(student_id):
    global students
    students = [student for student in students if student['id'] != student_id]
    return redirect('/')

@app.route('/calculate_average')
def calculate_average():
    if students:
        average_grade = sum(student['grade'] for student in students) / len(students)
        highest_grade = max(student['grade'] for student in students)
        return f"Average Grade: {average_grade:.2f}, Highest Grade: {highest_grade}"
    else:
        return "No students registered."

@app.route('/calculate_highest')
def calculate_highest():
    if students:
        highest_grade = max(student['grade'] for student in students)
        return f"Highest Grade: {highest_grade}"
    else:
        return "No students registered."

@app.route('/calculate_number_of_students')
def calculate_number_of_students():
    return f"Number of Students: {len(students)}"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
