from flask import Flask, render_template, request, jsonify
import json
import os
from datetime import datetime

app = Flask(__name__)

# JSON file path
STUDENTS_FILE = 'students.json'

# Initialize JSON file if it doesn't exist
def init_json_file():
    if not os.path.exists(STUDENTS_FILE):
        with open(STUDENTS_FILE, 'w') as f:
            json.dump([], f)

# Load students from JSON
def load_students():
    try:
        with open(STUDENTS_FILE, 'r') as f:
            return json.load(f)
    except:
        return []

# Save students to JSON
def save_students(students):
    with open(STUDENTS_FILE, 'w') as f:
        json.dump(students, f, indent=2)

# Home page - Display all students
@app.route('/')
def index():
    students = load_students()
    return render_template('index.html', students=students)

# API: Get all students (JSON response)
@app.route('/api/students', methods=['GET'])
def get_students():
    return jsonify(load_students())

# API: Add a new student
@app.route('/api/students', methods=['POST'])
def add_student():
    data = request.json
    students = load_students()
    
    # Generate ID (last ID + 1)
    new_id = max([s['id'] for s in students], default=0) + 1
    
    new_student = {
        'id': new_id,
        'name': data.get('name', '').strip(),
        'email': data.get('email', '').strip(),
        'phone': data.get('phone', '').strip(),
        'grade': data.get('grade', '').strip(),
        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    # Validation
    if not new_student['name']:
        return jsonify({'error': 'Name is required'}), 400
    
    students.append(new_student)
    save_students(students)
    return jsonify(new_student), 201

# API: Update a student
@app.route('/api/students/<int:student_id>', methods=['PUT'])
def update_student(student_id):
    data = request.json
    students = load_students()
    
    for student in students:
        if student['id'] == student_id:
            student['name'] = data.get('name', student['name']).strip()
            student['email'] = data.get('email', student['email']).strip()
            student['phone'] = data.get('phone', student['phone']).strip()
            student['grade'] = data.get('grade', student['grade']).strip()
            save_students(students)
            return jsonify(student)
    
    return jsonify({'error': 'Student not found'}), 404

# API: Delete a student
@app.route('/api/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    students = load_students()
    students = [s for s in students if s['id'] != student_id]
    save_students(students)
    return jsonify({'message': 'Student deleted'}), 200

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=8080, debug=True)
