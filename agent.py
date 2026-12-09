import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import requests
from bs4 import BeautifulSoup


# MQTT broker connection parameters

MQTT_HOST = "192.168.232.253"
MQTT_PORT = 1883
MQTT_TOPICS = "arduino/thermo, arduino/distance, arduino/knob, arduino/movement, arduino/buttons"


# Development prompt for the IoT dashboard

DEVELOPMENT_PROMPT = f"""
Build a real-time IoT dashboard with Flask and paho-mqtt 2.
MQTT broker: {MQTT_HOST}, port {MQTT_PORT}.
Read them with os.getenv("MQTT_HOST", "{MQTT_HOST}") and int(os.getenv("MQTT_PORT", "{MQTT_PORT}")).
Topics: {MQTT_TOPICS}. The sensor name is the last part of the topic.
Payloads are JSON objects with these fields:
arduino/thermo: temperature (float, Celsius), humidity (float, percent)
arduino/distance: distance_mm (float, millimetres), sent only when an object is near
arduino/knob: value (int), pressed (bool)
arduino/movement: x, y, z (float, g), roll, pitch, yaw (float, degrees per second)
arduino/buttons: A, B, C (bool)
sensors.py stores the latest data of every sensor and protects it with threading.Lock.
sensors.py has no Flask and no MQTT code.
Ignore unsupported topics and malformed payloads (invalid UTF-8, invalid JSON, not a JSON object).
app.py creates the Flask app and the MQTT client with mqtt.Client(mqtt.CallbackAPIVersion.VERSION2).
Subscribe to the topics in on_connect(client, userdata, flags, reason_code, properties).
Use reconnect_delay_set(min_delay=1, max_delay=30), connect_async() and loop_start().
Start MQTT only inside if __name__ == "__main__": so the tests never connect to the broker.
Run Flask with app.run(host="0.0.0.0", port=5000).
GET /api/sensors returns JSON with the MQTT connection status and the data of every sensor.
The page / updates every second with fetch("/api/sensors") and setInterval, without reloading.
When a sensor has no data yet, the page shows "No data".
"""

# Configuration

OLLAMA_URL = "http://127.0.0.1:11434"
EMBED_MODEL = "nomic-embed-text"
CODING_MODEL = "ollama_chat/qwen2.5-coder:3b"

DATABASE = Path("knowledge.json")
CONTEXT = Path("rag_context.md")

CHUNK_SIZE = 1200
TOP_K = 3
MAX_ATTEMPTS = 3

DOCUMENTATION = [
    # MQTT 
    "https://eclipse.dev/paho/files/paho.mqtt.python/html/client.html",
    "https://eclipse.dev/paho/files/paho.mqtt.python/html/migrations.html",
    # Flask
    "https://flask.palletsprojects.com/en/stable/quickstart/",
    # JSON 
    "https://docs.python.org/3.12/library/json.html",
    "https://docs.python.org/3.12/tutorial/errors.html",
    # Concurrent execution and thread safety
    "https://docs.python.org/3.12/library/threading.html",
    # Real-time web-based data visualization
    "https://flask.palletsprojects.com/en/stable/patterns/javascript/",
    "https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch",
    "https://developer.mozilla.org/en-US/docs/Web/API/Window/setInterval",
    # Automated software testing
    "https://flask.palletsprojects.com/en/stable/testing/",
    "https://docs.pytest.org/en/stable/how-to/assert.html",
    "https://docs.pytest.org/en/stable/how-to/fixtures.html",
    "https://docs.python.org/3.12/library/unittest.mock.html",
    "https://docs.pytest.org/en/stable/how-to/monkeypatch.html"
]

os.chdir(Path(__file__).resolve().parent)
os.environ["OLLAMA_API_BASE"] = OLLAMA_URL


# Generate embeddings using Ollama

def embed(texts):
    response = requests.post(
        OLLAMA_URL + "/api/embed",
        json={
            "model": EMBED_MODEL,
            "input": texts
        },
        timeout=300
    )

    response.raise_for_status()

    return response.json()["embeddings"]


# Download and index documentation

def build_knowledge():

    records = []

    for url in DOCUMENTATION:

        print("Downloading:", url)

        response = requests.get(url, timeout=60)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        for tag in soup.select(
            "script, style, nav, header, footer"
        ):
            tag.decompose()

        main = soup.find("main") or soup.body
        text = main.get_text(" ", strip=True)

        chunks = [
            text[i:i + CHUNK_SIZE]
            for i in range(0, len(text), CHUNK_SIZE - 200)
        ]

        for start in range(0, len(chunks), 16):

            batch = chunks[start:start + 16]

            vectors = embed([
                "search_document: " + chunk
                for chunk in batch
            ])

            for chunk, vector in zip(batch, vectors):

                records.append({
                    "source": url,
                    "text": chunk,
                    "embedding": vector
                })

    DATABASE.write_text(
        json.dumps(records),
        encoding="utf-8"
    )

    print("Indexed chunks:", len(records))


# Retrieve relevant documentation

def retrieve(task):

    records = json.loads(
        DATABASE.read_text(encoding="utf-8")
    )

    query = np.array(
        embed(["search_query: " + task])[0]
    )

    vectors = np.array([
        record["embedding"]
        for record in records
    ])

    scores = (vectors @ query) / (
        np.linalg.norm(vectors, axis=1)
        * np.linalg.norm(query)
        + 1e-12
    )

    indexes = np.argsort(scores)[-TOP_K:][::-1]

    sections = [
        DEVELOPMENT_PROMPT,
        "# Retrieved Technical Documentation"
    ]

    for index in indexes:

        record = records[index]

        print("Retrieved:", record["source"], round(float(scores[index]), 3))

        sections.append(
            "Source: " + record["source"]
            + "\n\n" + record["text"]
        )

    CONTEXT.write_text(
        "\n\n---\n\n".join(sections),
        encoding="utf-8"
    )


# Execute a shell command

def run(command):

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        errors="replace"
    )

    output = result.stdout + result.stderr

    print(output)

    return result.returncode, output


# Validate generated code

def test_project():

    code, output = run([
        sys.executable,
        "-m",
        "py_compile",
        "app.py",
        "sensors.py",
        "test_sensors.py"
    ])

    if code != 0:
        return code, output

    code, output = run([
        sys.executable,
        "-m",
        "pytest",
        "-q"
    ])

    if code != 0:
        return code, output

    return run([
        sys.executable,
        "-c",
        "from app import app; "
        "assert app.test_client().get('/').status_code == 200"
    ])


# Invoke Aider

def generate_code(task):

    return subprocess.run([
        "aider",
        "--model", CODING_MODEL,
        "--edit-format", "whole",
        "--map-tokens", "0",
        "--no-analytics",
        "--no-auto-commits",
        "--no-dirty-commits",
        "--yes-always",
        "--no-detect-urls",
        "--read", str(CONTEXT),
        "--read", "test_sensors.py",
        "--message", task,
        "app.py",
        "sensors.py"
    ]).returncode


# Main agent workflow

def main():

    if "--index" in sys.argv:
        build_knowledge()
        return

    if "--search" in sys.argv:
        question = " ".join(sys.argv[2:])
        retrieve(question)
        print(CONTEXT.read_text(encoding="utf-8"))
        return

    code, status = run([
        "git", "status", "--porcelain"
    ])

    if code != 0 or status.strip():

        print("Start with a clean Git working tree.")
        return

    if not DATABASE.exists():

        build_knowledge()

    print("\nChecking existing project...")

    code, output = test_project()

    if code != 0:

        print("Existing checks fail. The agent will try to fix them.")

    task = input("\nEnter development task: ")

    if not task.strip():
        return

    print("\nRetrieving documentation...")

    retrieve(task)

    prompt = (
        task
        + "\nUse the retrieved documentation as reference."
        + "\nPreserve existing functionality."
        + "\nDo not modify the existing tests."
    )

    for attempt in range(1, MAX_ATTEMPTS + 1):

        print(f"\nAttempt {attempt}/{MAX_ATTEMPTS}")

        code = generate_code(prompt)

        if code != 0:

            print("Aider execution failed.")
            return

        code, output = test_project()

        if code == 0:

            print("\nAll automated checks passed.")
            break

        prompt = (
            task
            + "\nCorrect the following errors:\n"
            + output[-4000:]
            + "\nDo not modify the existing tests."
        )

    else:

        print("Maximum correction attempts reached.")
        print("Changes were not pushed to GitHub.")
        return

    run(["git", "diff", "--", "app.py", "sensors.py"])

    code, changes = run([
        "git", "status", "--porcelain"
    ])

    if code != 0 or not changes.strip():

        print("No changes to publish.")
        return

    answer = input(
        "\nCommit and push changes to GitHub? (y/n): "
    )

    if answer.lower() != "y":

        print("Changes remain local.")
        return

    commands = [
        ["git", "add", "app.py", "sensors.py"],
        ["git", "commit", "-m", "RAG agent: " + task],
        ["git", "push", "origin", "main"]
    ]

    for command in commands:

        code, output = run(command)

        if code != 0:

            print("Git operation failed.")
            return

    print("Code pushed successfully.")
    print("Jenkins will detect the repository update.")


if __name__ == "__main__":
    main()
