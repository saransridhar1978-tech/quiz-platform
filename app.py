from flask import Flask, render_template, request, redirect, url_for, session
import json
import os

app = Flask(__name__)
app.secret_key = 'quiz123'

# Questions database
QUESTIONS = [
    {
        "id": 1,
        "question": "What is the capital of France?",
        "options": ["London", "Berlin", "Paris", "Madrid"],
        "answer": "Paris"
    },
    {
        "id": 2,
        "question": "Which language is used for web styling?",
        "options": ["Python", "CSS", "Java", "C++"],
        "answer": "CSS"
    },
    {
        "id": 3,
        "question": "What does CPU stand for?",
        "options": ["Central Process Unit", "Central Processing Unit",
                    "Computer Personal Unit", "Core Processing Unit"],
        "answer": "Central Processing Unit"
    },
    {
        "id": 4,
        "question": "Which planet is closest to the Sun?",
        "options": ["Venus", "Earth", "Mars", "Mercury"],
        "answer": "Mercury"
    },
    {
        "id": 5,
        "question": "What is 15 x 15?",
        "options": ["200", "225", "215", "250"],
        "answer": "225"
    },
    {
        "id": 6,
        "question": "Who invented the telephone?",
        "options": ["Edison", "Tesla", "Bell", "Newton"],
        "answer": "Bell"
    },
    {
        "id": 7,
        "question": "What is the largest ocean?",
        "options": ["Atlantic", "Indian", "Arctic", "Pacific"],
        "answer": "Pacific"
    },
    {
        "id": 8,
        "question": "Which programming language is known as the 'snake' language?",
        "options": ["Java", "Python", "Ruby", "Swift"],
        "answer": "Python"
    }
]

LEADERBOARD_FILE = 'leaderboard.json'

def load_leaderboard():
    if os.path.exists(LEADERBOARD_FILE):
        with open(LEADERBOARD_FILE, 'r') as f:
            return json.load(f)
    return []

def save_leaderboard(data):
    with open(LEADERBOARD_FILE, 'w') as f:
        json.dump(data, f)

@app.route('/')
def home():
    leaderboard = load_leaderboard()
    leaderboard = sorted(leaderboard, key=lambda x: x['score'], reverse=True)[:5]
    return render_template('home.html', leaderboard=leaderboard)

@app.route('/start', methods=['POST'])
def start():
    name = request.form.get('name', 'Player')
    session['name'] = name
    session['score'] = 0
    session['current'] = 0
    session['answers'] = []
    return redirect(url_for('quiz'))

@app.route('/quiz', methods=['GET', 'POST'])
def quiz():
    if 'current' not in session:
        return redirect(url_for('home'))

    if request.method == 'POST':
        selected = request.form.get('answer')
        current = session['current']
        correct = QUESTIONS[current]['answer']
        if selected == correct:
            session['score'] += 1
        session['answers'].append({
            'question': QUESTIONS[current]['question'],
            'selected': selected,
            'correct': correct,
            'is_correct': selected == correct
        })
        session['current'] += 1
        session.modified = True

    if session['current'] >= len(QUESTIONS):
        return redirect(url_for('result'))

    q = QUESTIONS[session['current']]
    progress = int((session['current'] / len(QUESTIONS)) * 100)
    return render_template('quiz.html', question=q,
                           number=session['current'] + 1,
                           total=len(QUESTIONS),
                           progress=progress)

@app.route('/result')
def result():
    if 'score' not in session:
        return redirect(url_for('home'))

    score = session['score']
    total = len(QUESTIONS)
    name = session['name']
    answers = session.get('answers', [])
    percentage = int((score / total) * 100)

    if percentage >= 80:
        grade = "Excellent! 🏆"
    elif percentage >= 60:
        grade = "Good Job! 👍"
    elif percentage >= 40:
        grade = "Keep Practicing! 📚"
    else:
        grade = "Try Again! 💪"

    # Save to leaderboard
    leaderboard = load_leaderboard()
    leaderboard.append({'name': name, 'score': score, 'total': total})
    save_leaderboard(leaderboard)

    return render_template('result.html', score=score, total=total,
                           name=name, percentage=percentage,
                           grade=grade, answers=answers)

if __name__ == '__main__':
    app.run(debug=True)