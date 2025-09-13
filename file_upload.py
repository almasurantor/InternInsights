import os
from flask import request

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def save_uploaded_files():
    # Check both files exist
    if 'resume_file' not in request.files or 'internship_file' not in request.files:
        return "Missing resume or internship file in request", 400

    resume = request.files['resume_file']
    internship = request.files['internship_file']

    if resume.filename == '' or internship.filename == '':
        return "No selected file for resume or internship", 400

    resume_path = os.path.join(UPLOAD_FOLDER, resume.filename)
    internship_path = os.path.join(UPLOAD_FOLDER, internship.filename)

    resume.save(resume_path)
    internship.save(internship_path)

    return resume_path, internship_path
