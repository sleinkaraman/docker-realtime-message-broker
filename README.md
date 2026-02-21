# Realtime Message Broker

A simple **real-time chat message broker** using Python, PostgreSQL, Redis, and WebSockets with Socket.IO.  
This project demonstrates a microservices-style architecture with a database for persistence and Redis for pub/sub messaging.


## 🚀 Features

- Real-time chat messaging using **Socket.IO**
- Message persistence in **PostgreSQL**
- Scalable pub/sub architecture with **Redis**
- Simple API for sending and receiving messages
- Dockerized for easy setup

---

## 🛠 Tech Stack

- **Python 3.9** – backend logic
- **PostgreSQL 13** – relational database
- **Redis 8** – pub/sub message broker
- **Eventlet** – async WebSocket handling
- **Docker & Docker Compose** – containerized environment

## ⚙️ Setup & Run

### 1. Clone the repository

```bash
git clone https://github.com/selinkaraman/docker-realtime-message-broker
cd docker-realtime-message-broker
```
### 2. Build & start Docker containers

```bash
docker compose down -v
docker compose build --no-cache
docker compose up
```
### 3. How it works:

- The app waits for PostgreSQL to be ready.
- It checks if the database exists, creates it if necessary.
- It initializes the chat_messages table.
- Messages sent by clients are published via Redis and saved in PostgreSQL.




