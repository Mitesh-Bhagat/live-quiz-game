# Live Quiz Game

A real-time multiplayer quiz application built with Python, Flask and Socket.IO. A host controls the quiz, players answer within 10 seconds, and a leaderboard displays scores after each question.

## Features

- PIN-protected host dashboard.
- Players join using their names.
- Real-time question broadcasting and countdown timer.
- Server-side deadline enforcement and duplicate-answer prevention.
- Speed-based scoring for correct answers.
- Leaderboard updates after every question.
- Reconnection using a browser-stored player token, preserving scores and previous answers.
- Live connected player count, excluding the host and counting unique player identities.
- Restart Quiz button with confirmation: resets scores, answers and question progress while retaining player identities and connections.
- Restart is restricted to authenticated hosts and is unavailable during an active question.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Real-time communication | Flask-SocketIO, Socket.IO |
| Frontend | HTML, CSS, JavaScript |
| Storage | In-memory Python dictionaries |
| Concurrency control | Threading RLock |

## Project Structure

```text
live-quiz-game/
├── app.py
├── requirements.txt
├── README.md
└── templates/
    ├── index.html
    ├── host.html
    └── player.html
```

## Installation and Setup

Prerequisites: Python 3.11 or a compatible Python version, pip, and an internet connection to load the Socket.IO client from its CDN.

```bash
git clone https://github.com/Mitesh-Bhagat/live-quiz-game.git
cd live-quiz-game
python -m pip install -r requirements.txt
python app.py
```

Open `http://localhost:5000` in a browser.

| Page | Address |
|---|---|
| Home | `http://localhost:5000/` |
| Host | `http://localhost:5000/host` |
| Player | `http://localhost:5000/player` |

Default host PIN: `1234`. To change it in PowerShell before starting the server:

```powershell
$env:HOST_PIN = "your-new-pin"
python app.py
```

## How to Play

1. Open the host dashboard and enter the host PIN.
2. Open the player page in separate browser profiles or private browsing sessions to simulate distinct players.
3. Join using a player name. The host dashboard displays the connected player count.
4. The host clicks **Start Quiz**, then **Next Question**.
5. Players select an answer within 10 seconds.
6. After the question ends, the correct answer is revealed and the leaderboard updates.
7. Repeat until all questions are completed. Click Next Question after the final question to announce completion.
8. Click **Restart Quiz** and confirm to reset the game. Click Start Quiz to begin again.

## Scoring System

Incorrect answers receive zero points. Correct answers receive points based on the remaining time measured by the server:

```text
Points = 100 + floor(remaining_seconds × 90)
```

For example, a correct answer with 8 seconds remaining earns 820 points. The theoretical maximum is 1,000 points per question. Late and duplicate submissions are rejected.

## System Architecture

```text
Host Dashboard ──┐
                 ├── Socket.IO ── Flask Server
Player Browsers ─┘                    │
                                      ├── Quiz state and timer
                                      ├── Answer validation and scoring
                                      ├── Player sessions
                                      └── Leaderboard and player count
```

The server is authoritative for quiz state, deadlines and scores. A lock protects shared state from concurrent modifications. Player tokens stored in localStorage allow reconnecting browsers to recover their existing identity while the server remains running.

## Design Note: Scaling to 100,000 Concurrent Players

The following six points describe a proposed production architecture, not features already implemented in this prototype.

1. **Horizontal scaling:** Deploy multiple asynchronous Socket.IO gateway instances behind a load balancer. Configure session affinity where required and provision capacity for simultaneous answer bursts.
2. **Question synchronization:** Use Redis Pub/Sub or a distributed messaging system to broadcast questions across gateways. Publish a shared scheduled start time and absolute deadline, synchronize server clocks and estimate client clock offsets. Network latency prevents guaranteed identical arrival times on every device.
3. **Atomic answer validation:** Use atomic Redis operations or Lua scripts to validate the quiz/question ID, player identity, deadline and duplicate-answer status together. Record server-side receipt time and calculate scores consistently.
4. **Shared and durable storage:** Store active quiz state, player sessions and scores in Redis. Persist quiz results and player records in a durable database such as PostgreSQL, with idempotent writes and recovery mechanisms.
5. **Efficient leaderboards:** Maintain rankings using Redis sorted sets. Broadcast top-ranked players and provide individual ranks on demand instead of sending the complete leaderboard to every player after each question.
6. **Reconnection and reliability:** Use secure session tokens, shared state, automatic reconnection and state resynchronization. Add rate limiting, monitoring, load testing, failure recovery and quiz-generation identifiers to isolate restarted rounds.

## Manual Test Checklist

- [ ] Host login accepts the correct PIN and rejects an incorrect PIN.
- [ ] Multiple players receive questions and can submit answers.
- [ ] Duplicate and late submissions are rejected by the server.
- [ ] Faster correct answers earn more points.
- [ ] Leaderboard updates after each question.
- [ ] Reconnecting players retain their scores and answer status.
- [ ] Connected player count updates on join, disconnect and reconnect.
- [ ] Restart resets scores and question progress without disconnecting players.
- [ ] Restart during an active question is rejected.

## Current Limitations

- This is a single-server prototype using in-memory storage; stopping the server loses game state.
- The client countdown may differ slightly from the server deadline due to network latency. The server enforces the actual deadline.
- Reconnection depends on retaining the browser's player token. Tabs sharing localStorage may represent the same player.
- The default PIN and development server are intended for local demonstration, not public production deployment.
- The proposed 100,000-player architecture has not been implemented or load-tested.
- The latest player-count and restart changes require end-to-end verification.

## Author

Mitesh Bhagat
