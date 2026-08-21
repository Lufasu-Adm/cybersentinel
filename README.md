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
