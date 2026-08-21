# 🛡️ CyberSentinel

**CyberSentinel** is a Mini-SIEM (Security Information and Event Management) and intelligent security monitoring platform designed to collect security events, apply detection rules, generate alerts, and visualize security incidents through a web dashboard.

The project is built as a full-stack cybersecurity monitoring system with a FastAPI backend, PostgreSQL database, and React-based frontend.

---

## ✨ Features

### 🔐 Authentication
- User registration and login
- JWT-based authentication
- Password hashing
- Protected API endpoints
- CORS configuration for frontend-backend communication

### 🖥️ Agent Management
- Create agents
- List agents by project
- Retrieve agent details
- Agent status and heartbeat information

### 📡 Log Source Management
- Register log sources
- Associate log sources with agents
- Store source type, path, format, and status
- Retrieve security events from specific log sources

### 🚨 Security Event Management
- Ingest security events through REST API
- Store source and destination IP addresses
- Store ports, protocols, usernames, hostnames, and raw logs
- Store structured `parsed_data`
- Retrieve individual events or events by log source

### 🧠 Detection Engine

CyberSentinel currently supports rule-based detection including:

#### SSH Brute Force Detection

Detects repeated failed SSH authentication attempts from the same source IP.

Example condition:

```json
{
  "event_type": "AUTHENTICATION",
  "protocol": "SSH",
  "authentication_result": "FAILED",
  "group_by": "source_ip"
}
```

#### Port Scan Detection

Detects multiple unique destination ports contacted by the same source IP within a defined time window.

Example condition:

```json
{
  "event_type": "NETWORK",
  "group_by": "source_ip",
  "unique_field": "destination_port"
}
```

#### SQL Injection Detection

Detects common SQL injection patterns inside web request logs.

Example patterns:

```json
{
  "event_type": "WEB",
  "patterns": [
    "union select",
    "' or 1=1",
    "or 1=1--",
    "information_schema",
    "select * from"
  ]
}
```

### 🔔 Alert Management

- Automatic alert generation from detection rules
- Alert severity classification
- Alert status management
- Occurrence counting
- Source and destination tracking
- First seen and last seen timestamps

Supported alert statuses:

```text
OPEN
ACKNOWLEDGED
RESOLVED
FALSE_POSITIVE
```

### 📊 Security Dashboard

The React dashboard provides:

- Total security events
- Open alerts
- Critical alerts
- High-severity alerts
- Event timeline
- Top source IP addresses
- Recent security alerts
- Detection severity visualization

---

## 🏗️ Architecture

```text
                         ┌─────────────────────┐
                         │      Frontend       │
                         │   React + Vite      │
                         └──────────┬──────────┘
                                    │
                                    │ REST API / JWT
                                    ▼
                         ┌─────────────────────┐
                         │       Backend       │
                         │ FastAPI + SQLAlchemy│
                         └──────────┬──────────┘
                                    │
              ┌─────────────────────┼─────────────────────┐
              │                     │                     │
              ▼                     ▼                     ▼
       Authentication        Detection Engine       Dashboard API
              │                     │                     │
              │                     ▼                     │
              │              Detection Rules             │
              │                     │                     │
              │                     ▼                     │
              │                  Alerts                   │
              │                                           │
              └───────────────────┬───────────────────────┘
                                  │
                                  ▼
                         ┌─────────────────────┐
                         │     PostgreSQL      │
                         │       Database      │
                         └─────────────────────┘
```

---

## 🧰 Tech Stack

### Backend
- Python
- FastAPI
- SQLAlchemy
- Pydantic
- PostgreSQL
- JWT
- Psycopg
- Uvicorn
- pwdlib

### Frontend
- React
- TypeScript
- Vite
- Axios
- Recharts
- CSS

### Development
- Git
- GitHub
- VS Code
- PowerShell

---

## 📁 Project Structure

```text
cybersentinel/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   │
│   ├── scripts/
│   └── ...
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── App.tsx
│   │   ├── App.css
│   │   └── index.css
│   └── ...
│
├── simulator/
├── ml/
├── docs/
├── docker-compose.yml
├── .gitignore
└── README.md
```

> `.env`, `.venv`, `node_modules`, and build artifacts should not be committed to the repository.

---

## 🚀 Getting Started

### 1. Clone Repository

```bash
git clone https://github.com/Lufasu-Adm/cybersentinel.git
cd cybersentinel
```

---

## ⚙️ Backend Setup

### Create Virtual Environment

Windows PowerShell:

```powershell
cd backend

python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

### Install Dependencies

```powershell
pip install -r requirements.txt
```

### Configure Environment

Create a `.env` file in the project root.

Example:

```env
DATABASE_URL=postgresql+psycopg://USERNAME:PASSWORD@localhost:5432/cybersentinel
JWT_SECRET=YOUR_SECURE_SECRET
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

> Never commit your real `.env` file or JWT secret to GitHub.

### Run Backend

```powershell
uvicorn app.main:app --reload
```

Backend:

```text
http://127.0.0.1:8000
```

Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

Health check:

```text
http://127.0.0.1:8000/health
```

Database health check:

```text
http://127.0.0.1:8000/health/db
```

---

## 🎨 Frontend Setup

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

The frontend will normally be available at:

```text
http://localhost:5173
```

If the port is already occupied, Vite may automatically use another port such as:

```text
http://localhost:5174
```

or:

```text
http://localhost:5175
```

---

## 🔑 Authentication Flow

```text
React Login
     │
     ▼
POST /api/v1/auth/login
     │
     ▼
JWT Access Token
     │
     ▼
localStorage
     │
     ▼
Axios Authorization Header
     │
     ▼
Protected FastAPI Endpoints
```

The frontend automatically attaches the JWT token using the `Authorization: Bearer <token>` header.

---

## 📡 API Overview

### Authentication

```http
POST /api/v1/auth/register
POST /api/v1/auth/login
```

### Projects

```http
POST /api/v1/projects
GET /api/v1/projects
GET /api/v1/projects/{project_id}
```

### Agents

```http
POST /api/v1/agents/projects/{project_id}
GET /api/v1/agents/projects/{project_id}
GET /api/v1/agents/{agent_id}
```

### Log Sources

```http
POST /api/v1/log-sources/agents/{agent_id}
GET /api/v1/log-sources/agents/{agent_id}
GET /api/v1/log-sources/{log_source_id}
```

### Security Events

```http
POST /api/v1/security-events
GET /api/v1/security-events/log-sources/{log_source_id}
GET /api/v1/security-events/{event_id}
```

### Detection Rules

```http
POST /api/v1/detection-rules/projects/{project_id}
GET /api/v1/detection-rules/projects/{project_id}
GET /api/v1/detection-rules/{rule_id}
```

### Alerts

```http
GET /api/v1/alerts/projects/{project_id}
GET /api/v1/alerts/{alert_id}
PATCH /api/v1/alerts/{alert_id}/status
```

### Dashboard

```http
GET /api/v1/dashboard/projects/{project_id}/summary
GET /api/v1/dashboard/projects/{project_id}/recent-alerts
GET /api/v1/dashboard/projects/{project_id}/event-timeline
GET /api/v1/dashboard/projects/{project_id}/top-sources
```

---

## 📊 Dashboard API

### Summary

```http
GET /api/v1/dashboard/projects/{project_id}/summary
```

Example response:

```json
{
  "total_events": 22,
  "open_alerts": 3,
  "critical_alerts": 1,
  "high_alerts": 2
}
```

### Recent Alerts

```http
GET /api/v1/dashboard/projects/{project_id}/recent-alerts
```

### Event Timeline

```http
GET /api/v1/dashboard/projects/{project_id}/event-timeline
```

### Top Source IPs

```http
GET /api/v1/dashboard/projects/{project_id}/top-sources
```

All protected dashboard endpoints require a valid JWT access token.

---

## 🔎 Detection Workflow

A security event follows this workflow:

```text
Security Event
      │
      ▼
Detection Engine
      │
      ▼
Active Detection Rules
      │
      ├── THRESHOLD
      └── PATTERN
      │
      ▼
Rule Match
      │
      ▼
Alert Generation
      │
      ▼
SOC Dashboard
```

---

## 🧪 Detection Scenarios

CyberSentinel has been tested with the following scenarios:

| Scenario | Rule Type | Severity | Detection |
|---|---|---:|---|
| SSH Brute Force | THRESHOLD | HIGH | ✅ |
| Port Scan | THRESHOLD | HIGH | ✅ |
| SQL Injection | PATTERN | CRITICAL | ✅ |

### SSH Brute Force

Detection condition:

```text
5 failed SSH authentication events
from the same source IP
within 60 seconds
```

Result:

```text
HIGH Alert
```

### Port Scan

Detection condition:

```text
5 unique destination ports
from the same source IP
within 60 seconds
```

Result:

```text
HIGH Alert
```

### SQL Injection

Detection condition:

```text
Web request contains known SQL injection patterns
```

Example:

```text
GET /search?q=' OR 1=1--
```

Result:

```text
CRITICAL Alert
```

---

## 🧪 Event Simulation

CyberSentinel includes simulation scripts for testing detection scenarios.

### SSH Brute Force

```powershell
python .\scripts\simulate_bruteforce.py
```

### Port Scan

```powershell
python .\scripts\simulate_port_scan.py
```

These simulators send events through the same REST API used by normal event ingestion and allow the Detection Engine to process them automatically.

---

## 🚨 Alert Lifecycle

Alerts support a basic incident response workflow:

```text
OPEN
  │
  ▼
ACKNOWLEDGED
  │
  ▼
RESOLVED
```

An alert can also be classified as:

```text
FALSE_POSITIVE
```

Example:

```text
SSH Brute Force Detection
        │
        ▼
      OPEN
        │
        ▼
 ACKNOWLEDGED
        │
        ▼
    RESOLVED
```

---

## 📈 Example Dashboard Data

The current development environment has demonstrated:

```text
Total Events      22
Open Alerts        3
Critical Alerts    1
High Alerts        2
```

Example incidents include:

```text
SQL Injection Detection
Severity: CRITICAL
Status: OPEN

Port Scan Detection
Severity: HIGH
Status: OPEN

SSH Brute Force Detection
Severity: HIGH
Status: OPEN

SSH Brute Force Detection
Severity: HIGH
Status: RESOLVED
```

Top source IP example:

```text
192.168.1.50
192.168.1.77
```

---

## 🔒 Security Considerations

- JWT is used for API authentication.
- Passwords are hashed instead of stored in plaintext.
- Protected endpoints validate the authenticated user.
- Project ownership is checked before accessing project resources.
- `.env` should never be committed.
- Development secrets should be replaced before production deployment.
- CORS should be restricted to trusted origins in production.
- JWT secrets should use sufficient cryptographic entropy.
- Production deployment should use HTTPS.

---

## 🛣️ Roadmap

- [ ] Real-time event ingestion
- [ ] WebSocket-based dashboard updates
- [ ] Alert filtering and search
- [ ] Alert detail pages
- [ ] Acknowledge/resolve actions from frontend
- [ ] Advanced detection rule types
- [ ] MITRE ATT&CK mapping visualization
- [ ] ML-based anomaly detection
- [ ] User and role management
- [ ] Agent heartbeat monitoring
- [ ] Production deployment
- [ ] Dockerized deployment
- [ ] Automated testing
- [ ] CI/CD pipeline
- [ ] Database migration workflow
- [ ] SIEM data retention policies

---

## 🎯 Project Status

**Status: MVP / Development**

The current implementation successfully demonstrates an end-to-end Mini-SIEM workflow:

```text
Authentication
      ↓
Projects
      ↓
Agents
      ↓
Log Sources
      ↓
Security Events
      ↓
Detection Rules
      ↓
Detection Engine
      ↓
Alerts
      ↓
Security Dashboard
```

CyberSentinel currently demonstrates automated detection and alert generation for:

- SSH Brute Force
- Port Scanning
- SQL Injection

---

## 👨‍💻 Author

**Jordan Wijayanto**

GitHub:  
https://github.com/Lufasu-Adm

LinkedIn:  
https://www.linkedin.com/in/jordan-wijayanto-adm/

Project Repository:  
https://github.com/Lufasu-Adm/cybersentinel

---

## 📜 License

This project is currently developed for educational, research, and portfolio purposes.
