from flask import Flask, render_template, request, redirect, url_for
import os
import random
from modules.parser import extract_text
from modules.anonymizer import anonymize_text
from modules.scorer import score_resume
from db import resumes_collection
from datetime import datetime
from bson import ObjectId

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

job_description = "Python SQL 2 years backend developer"


# HOME
@app.route('/')
def home():
    return render_template("home.html")


# ---------------- ADMIN DASHBOARD ----------------
@app.route('/admin')
def admin_dashboard():
    data = list(resumes_collection.find().sort("score", -1))
    return render_template("admin.html", data=data)


# ---------------- ADD COMMENT ----------------
@app.route('/comment/<id>', methods=['POST'])
def comment(id):
    comment_text = request.form['comment']

    resumes_collection.update_one(
        {"_id": ObjectId(id)},
        {"$set": {"admin_comment": comment_text}}
    )

    return redirect(url_for('admin_dashboard'))


# ---------------- STUDENT ----------------
@app.route('/student', methods=['GET', 'POST'])
def student():
    if request.method == 'POST':
        file = request.files['resume']

        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)

        text = extract_text(filepath)
        clean_text = anonymize_text(text)
        score, reason = score_resume(clean_text, job_description)

        # Generate Candidate ID
        candidate_id = "CAND" + str(random.randint(1000, 9999))

        resumes_collection.insert_one({
            "candidate_id": candidate_id,
            "filename": file.filename,
            "anonymized_text": clean_text,
            "score": score,
            "reason": reason,
            "admin_comment": "",
            "timestamp": datetime.utcnow()
        })

        return redirect(url_for('student_result', cid=candidate_id))

    return render_template("student.html")


# ---------------- STUDENT RESULT ----------------
@app.route('/result/<cid>')
def student_result(cid):
    data = resumes_collection.find_one({"candidate_id": cid})
    return render_template("student_result.html", data=data)


if __name__ == "__main__":
    app.run(debug=True)