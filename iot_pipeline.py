import paho.mqtt.client as mqtt
import json
import time
import random
from datetime import datetime

BROKER = "test.mosquitto.org"
PORT = 1883
TOPIC = "scitech/edge/device"
OUTPUT_FILE = "sensor_data.json"

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"Connected to MQTT Broker at {BROKER}:{PORT}")
        client.subscribe(TOPIC)
        print(f"Subscribed to {TOPIC}")
    else:
        print("Connection failed:", rc)

def on_message(client, userdata, msg):
    payload = msg.payload.decode()
    print(f"Received: {payload}")
    try:
        with open(OUTPUT_FILE, "r") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        data = []
    try:
        data.append(json.loads(payload))
    except json.JSONDecodeError:
        print("Invalid JSON skipped")
        return
    with open(OUTPUT_FILE, "w") as f:
        json.dump(data, f, indent=4)

def generate_sensor_data():
    return {
        "timestamp": datetime.now().isoformat(),
        "temperature": round(random.uniform(20.0, 30.0), 2),
        "energy_usage": round(random.uniform(100.0, 500.0), 2)
    }

def main():
    print("Starting IoT pipeline...")
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    print("Connecting to broker...")
    client.connect(BROKER, PORT, 60)
    client.loop_start()
    try:
        while True:
            payload = json.dumps(generate_sensor_data())
            client.publish(TOPIC, payload)
            print(f"Published: {payload}")
            time.sleep(5)
    except KeyboardInterrupt:
        print("Stopped by user")
    finally:
        client.loop_stop()
        client.disconnect()
        print("Disconnected from broker")

if __name__ == "__main__":
    main()
