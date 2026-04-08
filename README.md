# 🌡️ IoT Sensor Monitoring System

## 🚀 Overview

A real-time IoT system that collects sensor data from ESP8266, processes it using MQTT, and exposes it via a Flask API running in Docker.

## 🧠 Architecture

ESP8266 → MQTT Broker → Flask Backend → SQLite Database → REST API

## ⚙️ Tech Stack

* ESP8266 (NodeMCU)
* MQTT (Mosquitto)
* Python (Flask)
* Docker & Docker Compose
* SQLite

## 📡 Features

* Real-time sensor data transmission
* MQTT-based communication
* REST API endpoints
* Dockerized backend
* Database storage

## 🔗 API Endpoints

* `/api/sensors/latest`
* `/api/sensors/all`
* `/api/sensors/stats`

## ▶️ How to Run

```bash
docker compose up --build
```

## 📊 Sample Output

```json
{
  "temperature": 25.5,
  "humidity": 60,
  "last_update": "2026-04-08"
}
```

## 📌 Future Improvements

* Add real sensors (DHT11)
* Deploy to cloud
* Add frontend dashboard
