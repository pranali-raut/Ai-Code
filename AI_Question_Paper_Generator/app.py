from flask import Flask, render_template, request
import random
import re
import PyPDF2

app = Flask(__name__)

questions = []

def extract_questions(pdf):

    global questions
    questions = []

    reader = PyPDF2.PdfReader(pdf)

    for page in reader.pages:

        text = page.extract_text()

        if text:

            lines = text.split("\n")

            for line in lines:

                line = line.strip()

                if re.match(r'^Q\d+', line) or re.match(r'^\d+\.', line):

                    line = re.sub(r'^Q\d+\s*', '', line)
                    line = re.sub(r'^\d+\.\s*', '', line)

                    if len(line) > 10:
                        questions.append(line)


def generate_questions(total):

    if len(questions) < total:
        total = len(questions)

    selected = random.sample(questions, total)

    final_questions = []

    for q in selected:

        final_questions.append({
            "text": q,
            "difficulty": random.choice(["Low","Medium","High"]),
            "marks": 5
        })

    return final_questions


@app.route("/", methods=["GET","POST"])
def home():

    if request.method == "POST":

        subject = request.form["subject"]
        exam = request.form["exam"]
        marks = request.form["marks"]
        total_q = int(request.form["totalq"])

        pdf = request.files["pdf"]

        if pdf and pdf.filename != "":
            extract_questions(pdf)

        generated = generate_questions(total_q)

        return render_template(
            "paper.html",
            questions=generated,
            subject=subject,
            exam=exam,
            marks=marks
        )

    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)