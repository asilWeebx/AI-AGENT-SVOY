import paho.mqtt.client as mqtt
import json

def on_connect(client, userdata, flags, reason_code, properties):
    client.subscribe("arduino/thermo")
    client.subscribe("arduino/distance")
    client.subscribe("arduino/knob")
    client.subscribe("arduino/movement")
    client.subscribe("arduino/buttons")

def on_message(client, userdata, msg):
    try:
        print(f"Topic: {msg.topic}")
        print(f"Raw Payload: {msg.payload}")
        payload = msg.payload.decode('utf-8')
        data = json.loads(payload)
        for key, value in data.items():
            print(f"{key}: {value}, {type(value).__name__}")
    except json.JSONDecodeError:
        print("Invalid JSON")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

try:
    client.connect("192.168.232.253", 1883)
    client.loop_forever()
except KeyboardInterrupt:
    client.disconnect()
