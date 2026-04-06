import json
import time
import os
import torch
import torch.nn as nn
from confluent_kafka import Consumer
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS

# --- 1. PyTorch Neural Network Architecture ---
class TrafficPINN(nn.Module):
    def __init__(self):
        super(TrafficPINN, self).__init__()
        # Input Layer (2 inputs: Load & Rate of Change)
        # Hidden Layers (16 & 8 neurons)
        # Output Layer (1 output: Jam Probability)
        self.network = nn.Sequential(
            nn.Linear(2, 16),
            nn.Tanh(),
            nn.Linear(16, 8),
            nn.Tanh(),
            nn.Linear(8, 1),
            nn.Sigmoid()
        )

    def forward(self, x):
        return self.network(x)

# Model Initialize karein
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = TrafficPINN().to(device)
model.eval() # Inference mode on

# --- 2. Kalman Filter (Data Cleaning) ---
class KalmanFilter:
    def __init__(self, q, r, p, initial_value):
        self.q, self.r, self.p, self.x = q, r, p, initial_value
    def update(self, measurement):
        self.p = self.p + self.q
        k = self.p / (self.p + self.r)
        self.x = self.x + k * (measurement - self.x)
        self.p = (1 - k) * self.p
        return self.x

# --- 3. Configuration ---
TOKEN = "04rBPR5CLYFcBkwkaRblXUbOBs-WE5ySv1K6CtVGkDRQxvsq2ZeoahP65492-Azo8yZ5FBqy7K8NcBwwfcmABA=="
client = InfluxDBClient(url="http://localhost:8086", token=TOKEN, org="myorg")
write_api = client.write_api(write_api_compose_type=SYNCHRONOUS)

kf = KalmanFilter(q=0.1, r=2.0, p=1.0, initial_value=50.0)
prev_clean_val = 50.0

conf = {'bootstrap.servers': "localhost:9092", 'group.id': "pinn-group", 'auto.offset.reset': 'earliest'}
consumer = Consumer(conf)
consumer.subscribe(['traffic_sensors'])

print(f"🚀 Level 6: PyTorch-PINN Brain is Live on {device}!")

try:
    while True:
        msg = consumer.poll(1.0)
        if msg is None: continue
        
        # Kafka se data lena
        data = json.loads(msg.value().decode('utf-8'))
        raw_val = data['value']
        
        # Step 1: Kalman Filter se Noise saaf karna
        clean_val = kf.update(raw_val)
        
        # Step 2: Rate of Change (ROC) nikalna
        roc = clean_val - prev_clean_val
        prev_clean_val = clean_val
        
        # Step 3: PyTorch Inference (Prediction)
        with torch.no_grad():
            # Inputs ko Tensor mein convert karna [Normalized Load, Normalized ROC]
            input_tensor = torch.tensor([[clean_val/100.0, roc/10.0]], dtype=torch.float32).to(device)
            prediction = model(input_tensor)
            jam_prob = float(prediction[0][0]) * 100 # Percentage mein badalna

        # Step 4: Status & Automation Trigger
        status = "NORMAL"
        if jam_prob > 75.0 or clean_val > 70.0:
            status = "CRITICAL"
            print(f"⚠️  DANGER! Jam Risk: {jam_prob:.2f}%. Triggering Simulation...")
            # Signal file generate karna jo automation.py read karega
            with open("trigger_signal.txt", "w") as f:
                f.write(f"TRIGGER_SIMULATION|LOAD:{clean_val:.2f}|RISK:{jam_prob:.2f}")

        # Step 5: InfluxDB mein save karna
        point = Point("bridge_ai_analysis") \
            .tag("sensor_id", data['sensor_id']) \
            .tag("status", status) \
            .field("raw_noise", float(raw_val)) \
            .field("clean_signal", float(clean_val)) \
            .field("jam_probability", float(jam_prob)) \
            .time(int(data['timestamp'] * 1e9), WritePrecision.NS)
        
        write_api.write("digital_twin", "myorg", point)
        
except KeyboardInterrupt:
    print("Monitoring Stopped.")
finally:
    consumer.close()