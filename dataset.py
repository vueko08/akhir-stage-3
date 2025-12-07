import paho.mqtt.client as mqtt
import csv
import os
from datetime import datetime

BROKER = "broker.hivemq.com"    # Atau host HiveMQ Cloud kamu
PORT = 1883
TOPICS = [("pir/status", 0), ("relay/status", 0)]

csv_file = "dataset.csv"

# Variabel penyimpanan sementara
current_pir = None
current_relay = None

# Buat file CSV jika belum ada
if not os.path.exists(csv_file):
    with open(csv_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "pir", "relay"])
    print("Created dataset.csv")

def save_row():
    """Simpan satu baris ke CSV."""
    if current_pir is None or current_relay is None:
        return  # tunggu sampai dua-duanya ada data

    with open(csv_file, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), current_pir, current_relay])

    print(f"Saved → PIR={current_pir}, Relay={current_relay}")

def on_connect(client, userdata, flags, rc):
    print("Connected MQTT with code:", rc)
    for t, q in TOPICS:
        client.subscribe(t)
        print("Subscribed to:", t)

def on_message(client, userdata, msg):
    global current_pir, current_relay

    payload = msg.payload.decode()
    print(f"Topic: {msg.topic} → {payload}")

    if msg.topic == "pir/status":
        current_pir = int(payload)

    if msg.topic == "relay/status":
        current_relay = int(payload)

    # Simpan setiap ada update dari salah satu sensor
    save_row()

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

print("Connecting to MQTT...")
client.connect(BROKER, PORT, 60)

client.loop_forever()
