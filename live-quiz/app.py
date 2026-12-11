from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit
from threading import RLock
import time
import uuid
import os

app = Flask(__name__)
socketio = SocketIO(app, async_mode="threading")
lock = RLock()

HOST_PIN = os.getenv("HOST_PIN", "1234")

players = {}
sessions = {}
hosts = set()

questions = [
    {
        "question": "What does CPU stand for?",
        "options": ["Central Processing Unit", "Computer Power Unit",
                    "Central Program Unit", "Control Processing Unit"],
        "answer": 0
    },
    {
        "question": "Which language is used to style web pages?",
        "options": ["Python", "HTML", "CSS", "SQL"],
        "answer": 2
    },
    {
        "question": "Which protocol is used for web browsing?",
        "options": ["FTP", "HTTP", "SMTP", "SSH"],
        "answer": 1
    }
]

game = {
    "started": False,
    "active": False,
    "index": -1,
    "start": 0,
    "deadline": 0
}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/host")
def host():
    return render_template("host.html")


@app.route("/player")
def player():
    return render_template("player.html")


def leaderboard():
    return sorted(
        [{"name": p["name"], "score": p["score"]}
         for p in players.values()],
        key=lambda p: p["score"],
        reverse=True
    )


def question_data():
    q = questions[game["index"]]
    return {
        "id": game["index"],
        "question": q["question"],
        "options": q["options"],
        "deadline": game["deadline"],
        "server_time": time.time()
    }


@socketio.on("host_login")
def host_login(data):
    with lock:
        if data.get("pin") != HOST_PIN:
            return {"ok": False}

        hosts.add(request.sid)
        emit("player_count", len(set(sessions.values())))
        return {"ok": True}


@socketio.on("join")
def join(data):
    with lock:
        token = data.get("token")

        if not token or token not in players:
            token = uuid.uuid4().hex
            players[token] = {
                "name": str(data.get("name") or "Player")[:30],
                "score": 0,
                "answered": set()
            }

        sessions[request.sid] = token
        p = players[token]
        socketio.emit("player_count", len(set(sessions.values())))

        emit("joined", {
            "token": token,
            "name": p["name"],
            "score": p["score"]
        })

        emit("leaderboard", leaderboard())
        if game["index"] == len(questions) - 1 and not game["active"]:
            emit("quiz_finished", leaderboard())
            return

        
        if game["active"] and time.time() < game["deadline"]:
            payload = question_data()
            payload["answered"] = game["index"] in p["answered"]
            emit("question", payload)


@socketio.on("start_quiz")
def start_quiz():
    with lock:
        if request.sid not in hosts:
            return {"ok": False}

        if game["started"]:
            return {"ok": False, "message": "Quiz already started"}

        game["started"] = True
        socketio.emit("quiz_started")
        return {"ok": True}


@socketio.on("next_question")
def next_question():
    with lock:
        if request.sid not in hosts or not game["started"]:
            return {"ok": False}

        if game["active"]:
            return {"ok": False, "message": "Question still active"}

        if game["index"] + 1 >= len(questions):
            socketio.emit("quiz_finished", leaderboard())
            return {"ok": True}

        game["index"] += 1
        game["start"] = time.time()
        game["deadline"] = game["start"] + 10
        game["active"] = True

        socketio.emit("question", question_data())

        socketio.start_background_task(
            end_question, game["index"]
        )

        return {"ok": True}


def end_question(question_id):
    socketio.sleep(10)

    with lock:
        if game["index"] != question_id:
            return

        game["active"] = False

        socketio.emit("question_ended", {
            "answer": questions[question_id]["answer"]
        })

        socketio.emit("leaderboard", leaderboard())


@socketio.on("submit_answer")
def submit_answer(data):
    received = time.time()

    with lock:
        token = sessions.get(request.sid)

        if not token:
            return {"ok": False, "message": "Join first"}

        if not game["active"] or received >= game["deadline"]:
            return {"ok": False, "message": "Time expired"}

        qid = game["index"]

        if data.get("id") != qid:
            return {"ok": False, "message": "Invalid question"}

        p = players[token]

        if qid in p["answered"]:
            return {"ok": False, "message": "Already answered"}

        option = data.get("option")

        if type(option) is not int or option not in range(4):
            return {"ok": False, "message": "Invalid option"}

        p["answered"].add(qid)

        correct = option == questions[qid]["answer"]
        points = 0

        if correct:
            remaining = max(0, game["deadline"] - received)
            points = 100 + int(remaining * 90)
            p["score"] += points

        return {
            "ok": True,
            "message": "Answer submitted"
        }

@socketio.on("restart_quiz")
def restart_quiz():
    with lock:
        if request.sid not in hosts:
            return {"ok": False, "message": "Unauthorized"}

        if game["active"]:
            return {
                "ok": False,
                "message": "Wait until the current question ends"
            }

        game.update({
            "started": False,
            "active": False,
            "index": -1,
            "start": 0,
            "deadline": 0
        })

        for p in players.values():
            p["score"] = 0
            p["answered"].clear()

        socketio.emit("quiz_restarted")
        socketio.emit("leaderboard", leaderboard())

        return {"ok": True}
@socketio.on("disconnect")
def disconnect():
    with lock:
        sessions.pop(request.sid, None)
        hosts.discard(request.sid)
        socketio.emit("player_count", len(set(sessions.values())))


if __name__ == "__main__":
    socketio.run(
        app,
        host="0.0.0.0",
        port=5000,
        allow_unsafe_werkzeug=True
    )