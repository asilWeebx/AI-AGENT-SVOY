import sys
from flask import Flask, render_template_string, request, redirect

app = Flask(__name__)

students = []

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        name = request.form['name']
        grade = int(request.form['grade'])
        students.append({'name': name, 'grade': grade})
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
                        <th>Name</th>
                        <th>Grade</th>
                    </tr>
                    {% for student in students %}
                    <tr>
                        <td>{{ student.name }}</td>
                        <td>{{ student.grade }}</td>
                    </tr>
                    {% endfor %}
                </table>
            </body>
            </html>
        ''', students=students)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
