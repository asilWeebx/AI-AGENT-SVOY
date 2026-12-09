import json
import threading
import time

TOPICS = ["arduino/thermo", "arduino/distance", "arduino/knob", "arduino/movement", "arduino/buttons"]
lock = threading.Lock()
connected = False
data = {}

def reset():
    with lock:
        global connected
        connected = False
        for topic in TOPICS:
            data[topic.split('/')[-1]] = {'data': None, 'updated': None}

def process_message(topic, payload):
    if topic not in TOPICS:
        return False
    try:
        value = json.loads(payload.decode('utf-8'))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return False
    if not isinstance(value, dict):
        return False
    with lock:
        data[topic.split('/')[-1]] = {'data': value, 'updated': time.time()}
    return True

def get_sensors():
    with lock:
        return {name: dict(item) for name, item in data.items()}

def set_connected(value):
    with lock:
        global connected
        connected = bool(value)

def is_connected():
    return connected

reset()
