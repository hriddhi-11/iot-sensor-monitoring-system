from flask import Flask, jsonify, render_template_string
import paho.mqtt.client as mqtt
import sqlite3
import threading
import os
from datetime import datetime

app = Flask(__name__)

# Configuration
BROKER = os.getenv('MQTT_BROKER', 'localhost')
PORT = int(os.getenv('MQTT_PORT', 1883))
DATABASE = 'iot_sensors.db'

# Store latest readings
latest_readings = {
    'temperature': None,
    'humidity': None,
    'last_update': None
}

# Database setup
def init_db():
    conn = sqlite3.connect(DATABASE)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS sensor_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sensor_type TEXT NOT NULL,
            value REAL NOT NULL,
            unit TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect(DATABASE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

# MQTT Callbacks
def on_connect(client, userdata, flags, rc):
    print(f"Connected to MQTT broker with result code {rc}")
    client.subscribe("sensors/esp8266/#")
    print("Subscribed to: sensors/esp8266/#")

def on_message(client, userdata, msg):
    topic = msg.topic
    value = float(msg.payload.decode())
    
    # Determine sensor type from topic
    if 'temperature' in topic:
        sensor_type = 'temperature'
        unit = '°C'
        latest_readings['temperature'] = value
    elif 'humidity' in topic:
        sensor_type = 'humidity'
        unit = '%'
        latest_readings['humidity'] = value
    else:
        sensor_type = topic.split('/')[-1]
        unit = ''
    
    latest_readings['last_update'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Store in database
    conn = get_db()
    conn.execute(
        "INSERT INTO sensor_data (sensor_type, value, unit) VALUES (?, ?, ?)",
        (sensor_type, value, unit)
    )
    conn.commit()
    conn.close()
    
    print(f"[MQTT] {topic}: {value}{unit}")

# Start MQTT client
def start_mqtt_client():
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(BROKER, PORT, 60)
    client.loop_forever()

# Flask Routes
@app.route('/')
def index():
    html = '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>IoT Sensor Dashboard</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 800px;
                margin: 50px auto;
                padding: 20px;
                background: #f5f5f5;
            }
            .card {
                background: white;
                padding: 20px;
                margin: 20px 0;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            .sensor-value {
                font-size: 48px;
                font-weight: bold;
                color: #2196F3;
            }
            .sensor-label {
                color: #666;
                font-size: 14px;
                text-transform: uppercase;
            }
            h1 {
                color: #333;
                text-align: center;
            }
            .timestamp {
                color: #999;
                font-size: 12px;
                text-align: right;
            }
        </style>
        <script>
            function updateData() {
                fetch('/api/sensors/latest')
                    .then(response => response.json())
                    .then(data => {
                        document.getElementById('temp').textContent = 
                            data.temperature ? data.temperature.toFixed(2) : '--';
                        document.getElementById('humidity').textContent = 
                            data.humidity ? data.humidity.toFixed(2) : '--';
                        document.getElementById('timestamp').textContent = 
                            'Last update: ' + (data.last_update || 'Never');
                    });
            }
            
            // Update every 2 seconds
            setInterval(updateData, 2000);
            updateData();
        </script>
    </head>
    <body>
        <h1>🌡️ IoT Sensor Dashboard</h1>
        
        <div class="card">
            <div class="sensor-label">Temperature</div>
            <div class="sensor-value"><span id="temp">--</span> °C</div>
        </div>
        
        <div class="card">
            <div class="sensor-label">Humidity</div>
            <div class="sensor-value"><span id="humidity">--</span> %</div>
        </div>
        
        <div class="timestamp" id="timestamp">Last update: Never</div>
        
        <div class="card">
            <h3>API Endpoints:</h3>
            <ul>
                <li><a href="/api/sensors/latest">/api/sensors/latest</a> - Latest readings</li>
                <li><a href="/api/sensors/all">/api/sensors/all</a> - All readings (last 100)</li>
                <li><a href="/api/sensors/stats">/api/sensors/stats</a> - Statistics</li>
            </ul>
        </div>
    </body>
    </html>
    '''
    return render_template_string(html)

@app.route('/api/sensors/latest')
def get_latest():
    return jsonify(latest_readings)

@app.route('/api/sensors/all')
def get_all():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM sensor_data ORDER BY timestamp DESC LIMIT 100")
    data = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(data)

@app.route('/api/sensors/stats')
def get_stats():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT 
            sensor_type,
            COUNT(*) as count,
            AVG(value) as average,
            MIN(value) as minimum,
            MAX(value) as maximum
        FROM sensor_data
        GROUP BY sensor_type
    ''')
    stats = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(stats)

if __name__ == '__main__':
    print("=" * 50)
    print("IoT Sensor Monitoring System Starting...")
    print("=" * 50)
    
    init_db()
    
    # Start MQTT listener in background
    mqtt_thread = threading.Thread(target=start_mqtt_client, daemon=True)
    mqtt_thread.start()
    print("✓ MQTT client started")
    
    print("✓ Database initialized")
    print("✓ Flask API starting on http://localhost:5000")
    print("=" * 50)
    
    # Start Flask
    app.run(host='0.0.0.0', port=5000, debug=False)
