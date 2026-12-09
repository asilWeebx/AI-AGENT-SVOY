import os
import paho.mqtt.client as mqtt
from flask import Flask, jsonify
import sensors

MQTT_HOST = os.getenv('MQTT_HOST', '192.168.232.253')
MQTT_PORT = int(os.getenv('MQTT_PORT', '1883'))

app = Flask(__name__)

PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>IoT Monitoring Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body>
    <h1>IoT Monitoring Dashboard</h1>
    <p id='status'>MQTT disconnected</p>
    <h2>Temperature</h2>
    <canvas id='tempChart' height='100'></canvas>
    <div id='sensors'></div>
    <script>
        const tempChart = new Chart(document.getElementById('tempChart'), {
            type: 'line',
            data: {labels: [], datasets: [{label: 'Temperature (C)', data: [], borderColor: 'red', tension: 0.3}]},
            options: {animation: false}
        });
        let lastUpdate = null;
        async function refresh() {
            const response = await fetch('/api/sensors');
            const data = await response.json();
            const status = data.connected ? 'MQTT connected' : 'MQTT disconnected';
            document.getElementById('status').innerText = status;
            const sensorsDiv = document.getElementById('sensors');
            const thermo = data.sensors.thermo;
            if (thermo && thermo.data && thermo.updated !== lastUpdate) {
                lastUpdate = thermo.updated;
                tempChart.data.labels.push(new Date(thermo.updated * 1000).toLocaleTimeString());
                tempChart.data.datasets[0].data.push(thermo.data.temperature);
                if (tempChart.data.labels.length > 60) {
                    tempChart.data.labels.shift();
                    tempChart.data.datasets[0].data.shift();
                }
                tempChart.update();
            }
            sensorsDiv.innerHTML = '';
            for (const [name, item] of Object.entries(data.sensors)) {
                const sensorDiv = document.createElement('div');
                sensorDiv.innerHTML = `<strong>${name}</strong>: ${item.data ? JSON.stringify(item.data) : 'No data'}`;
                sensorsDiv.appendChild(sensorDiv);
            }
        }
        refresh();
        setInterval(refresh, 1000);
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return PAGE

@app.route('/api/sensors')
def api_sensors():
    return jsonify({'connected': sensors.is_connected(), 'broker': MQTT_HOST, 'sensors': sensors.get_sensors()})

def on_connect(client, userdata, flags, reason_code, properties):
    sensors.set_connected(True)
    for topic in sensors.TOPICS:
        client.subscribe(topic)

def on_disconnect(client, userdata, flags, reason_code, properties):
    sensors.set_connected(False)

def on_message(client, userdata, message):
    sensors.process_message(message.topic, message.payload)

def start_mqtt():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message
    client.reconnect_delay_set(min_delay=1, max_delay=30)
    client.connect_async(MQTT_HOST, MQTT_PORT)
    client.loop_start()

if __name__ == '__main__':
    start_mqtt()
    app.run(host='0.0.0.0', port=5000)
