# Live Quiz Game

## 1. Project Overview

A real-time multiplayer quiz application where a host broadcasts questions, players submit answers within 10 seconds, and scores are calculated based on accuracy and response speed.

## 2. Technology Stack

- Frontend: HTML, CSS, JavaScript
- Backend: Python, Flask
- Real-time Communication: Socket.IO
- Storage: In-memory data structures

## 3. Features

- Host authentication using PIN
- Real-time multiplayer quiz
- 10-second question timer
- Server-side answer validation
- Duplicate answer prevention
- Late answer rejection
- Speed-based scoring
- Live leaderboard
- Automatic player reconnection and score recovery

## 4. System Architecture

```text
Host Dashboard
       |
   Flask Server
       |
    Socket.IO
       |
  +----+----+
  |         |
Player 1  Player 2
```

## 5. Installation and Execution

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the application:

```bash
python app.py
```

Open localhost:5000 in your browser.

- Host Panel: localhost:5000/host
- Player Panel: localhost:5000/player
- Default Host PIN: 1234

## 6. Scoring Mechanism

Correct answers receive points based on the remaining time.

```text
Score = 100 + (Remaining Seconds × 90)
```

- Maximum score: 1000 points
- Minimum correct answer score: 100 points
- Incorrect answer: 0 points
- Duplicate or late answers: Rejected

The server determines answer validity and scoring rather than trusting the client.

## 7. Design Note: Scaling to 100,000 Players

1. **Load Balancing:** Deploy multiple application servers behind a load balancer to distribute concurrent player connections and requests.

2. **Real-time Communication:** Use distributed Socket.IO servers with Redis Pub/Sub to broadcast questions across all connected players. Use a shared server-controlled deadline to minimize timing differences.

3. **Answer Validation:** Use server-side timestamps and atomic Redis operations to prevent duplicate submissions, reject late answers and ensure consistent scoring across servers.

4. **Distributed Storage:** Use Redis for active quiz sessions and scores, with PostgreSQL for persistent player records and quiz results.

5. **Leaderboard Optimization:** Use Redis Sorted Sets to maintain rankings efficiently. Broadcast only top-ranked players and individual rankings to reduce network traffic.

6. **Reconnection and Reliability:** Use authenticated player tokens and shared session storage to restore scores, current questions and remaining time after reconnection. Use load testing and monitoring to validate system capacity.

## 8. Security

- Host PIN authentication
- Unique player session tokens
- Server-side deadline enforcement
- Server-side scoring
- Thread-safe answer processing

## 9. Current Limitations

- Data is stored in memory and resets when the server restarts.
- The prototype uses predefined questions.
- The frontend requires internet access to load the Socket.IO client library.
- Network latency can affect question delivery and response times.
- The prototype has not been load-tested with 100,000 concurrent players.
- Production deployment requires stronger authentication, persistent storage and distributed infrastructure.

## 10. Future Enhancements

- Database integration
- Custom question management
- Multiple quiz rooms
- Scheduled daily quizzes
- Improved authentication
- Cloud deployment and horizontal scaling