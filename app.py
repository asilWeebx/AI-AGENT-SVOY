import sys
from flask import Flask, render_template_string, request, redirect

app = Flask(__name__)

students = []

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        name = request.form['name']
        grade = int(request.form['grade'])
        if not name or not grade:
            return render_template_string('''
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
                    <p>Please enter a valid name and grade.</p>
                </body>
                </html>
            ''')
        elif grade < 0 or grade > 100:
            return render_template_string('''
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
                    <p>Grade must be between 0 and 100.</p>
                </body>
                </html>
            ''')
        else:
            student_id = len(students) + 1
            students.append({'id': student_id, 'name': name, 'grade': grade})
            return redirect('/')
    else:
        return render_template_string('''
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
                        <td><a href="/delete/{{ student.id }}">Delete</a></td>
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
        ''', students=students, average_grade=0, highest_grade=0, number_of_students=len(students))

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
