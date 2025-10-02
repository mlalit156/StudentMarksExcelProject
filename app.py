from flask import Flask, request, render_template, send_file
import pandas as pd
import os

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "uploads"
app.config["PROCESSED_FOLDER"] = "processed"

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
os.makedirs(app.config["PROCESSED_FOLDER"], exist_ok=True)

def calculate_marks(df):
    # Attendance rule
    def attendance_marks(p):
        if p >= 90: return 10
        elif p >= 85: return 9
        elif p >= 80: return 8
        elif p >= 75: return 7
        else: return 6

    # Assignment rule
    def assignment_marks(a):
        if a == 5: return 10
        elif a == 4: return 8
        elif 1 <= a <= 3: return 6
        else: return 0

    df['AttendanceMarks'] = df['Attendance%'].apply(attendance_marks)
    df['AssignmentMarks'] = df['Assignments'].apply(assignment_marks)
    df['Total'] = df['Sessional1'] + df['Sessional2'] + df['AttendanceMarks'] + df['AssignmentMarks']
    return df

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        if "file" not in request.files:
            return "No file uploaded"
        file = request.files["file"]
        if file.filename == "":
            return "No selected file"
        if file:
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
            file.save(filepath)

            df = pd.read_excel(filepath)
            df = calculate_marks(df)

            output_path = os.path.join(app.config["PROCESSED_FOLDER"], "Final_Marks.xlsx")
            df.to_excel(output_path, index=False)

            return send_file(output_path, as_attachment=True)

    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
