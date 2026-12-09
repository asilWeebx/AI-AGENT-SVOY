import pytest
import sensors
from app import app

@pytest.fixture(autouse=True)
def reset_sensors():
    sensors.reset()

def test_valid_message_is_stored():
    assert sensors.process_message("arduino/thermo", b'{"temperature": 21.5, "humidity": 38.0}') == True
    assert sensors.get_sensors()["thermo"]["data"] == {"temperature": 21.5, "humidity": 38.0}

def test_invalid_json_is_ignored():
    assert sensors.process_message("arduino/thermo", b"not json") == False
    assert sensors.get_sensors()["thermo"]["data"] is None

def test_non_object_json_is_ignored():
    assert sensors.process_message("arduino/thermo", b"[1, 2, 3]") == False
    assert sensors.get_sensors()["thermo"]["data"] is None

def test_invalid_utf8_is_ignored():
    assert sensors.process_message("arduino/thermo", b"\xff\xfe") == False
    assert sensors.get_sensors()["thermo"]["data"] is None

def test_unsupported_topic_is_ignored():
    assert sensors.process_message("arduino/unknown", b'{"temperature": 21.5, "humidity": 38.0}') == False
    assert "unknown" not in sensors.get_sensors()

def test_no_data_before_messages():
    for sensor in sensors.get_sensors().values():
        assert sensor["data"] is None

def test_connection_status():
    sensors.set_connected(True)
    assert sensors.is_connected() == True

def test_index_page():
    response = app.test_client().get("/")
    assert response.status_code == 200

def test_api_returns_json():
    response = app.test_client().get("/api/sensors")
    assert response.is_json
    data = response.json
    assert data["connected"] is False
    assert "thermo" in data["sensors"]

def test_api_returns_sensor_data():
    sensors.process_message("arduino/thermo", b'{"temperature": 21.5, "humidity": 38.0}')
    response = app.test_client().get("/api/sensors")
    data = response.json
    assert data["sensors"]["thermo"]["data"]["temperature"] == 21.5
