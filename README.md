# RTNS - Real-Time Notification Service

RTNS is a lightweight, high-performance notification service built with **FastAPI**, **SQLAlchemy** (async), and **WebSockets**. It allows you to store notifications in a database and push them in real-time to connected clients.

## 🚀 Features
- **Real-Time Delivery**: Push notifications instantly via WebSockets.
- **Persistence**: Store notifications in SQLite (configurable via `.env`).
- **Scalable Design**: Connection manager handles thousands of concurrent WebSocket connections.
- **Environment Driven**: Fully configurable using `.env` files.

---

## 🛠️ Prerequisites
- Python 3.12+
- Docker & Docker Compose (optional, for containerized setup)

---

## 💻 Local Setup (with venv)

1. **Clone the repository**:
   ```bash
   git clone https://github.com/samirpandey2020/rtns-backend.git
   cd rtns-backend
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   Create a `.env` file in the root directory (or copy from `.env.example`):
   ```bash
   cp .env.example .env
   ```

5. **Run the application**:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```
   The API will be available at `http://localhost:8000`.

---

## 🐳 Docker Setup

Run the entire stack with a single command:

```bash
docker-compose up --build
```

- The service will be available at `http://localhost:8000`.
- The database file will be persisted in a Docker volume.

---

## 🛰️ API Reference

### REST Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/notifications/` | Create a new notification and push to WS. |
| `GET` | `/notifications/{user_id}` | Get notification history for a user. |
| `GET` | `/health` | Health check. |

### WebSocket Endpoints
| Endpoint | Description |
|----------|-------------|
| `ws://localhost:8000/ws/{user_id}` | Connect to listen for real-time notifications. |

---

## 🧪 Testing

You can use the included test script to simulate concurrent WebSocket clients:

```bash
python test/test_ws_client.py
```

To trigger a notification for test, use `curl` or Postman:

```bash
curl -X 'POST' \
  'http://localhost:8000/notifications/' \
  -H 'Content-Type: application/json' \
  -d '{
  "user_id": "1",
  "message": "Test notification!"
}'
```
