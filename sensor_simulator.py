import json
import time
import random
from confluent_kafka import Producer

# Kafka Configuration
conf = {'bootstrap.servers': "localhost:9092"}
producer = Producer(conf)

def delivery_report(err, msg):
    if err is not None:
        print(f"Message delivery failed: {err}")
    else:
        print(f"Message delivered to {msg.topic()} [{msg.partition()}]")

def generate_sensor_data():
    topics = ['traffic_sensors', 'temp_sensors', 'load_sensors']
    
    print("Starting Physical Twin Data Simulation... (Ctrl+C to stop)")
    
    while True:
        # 1. Traffic Data (Vehicles per minute) + Noise
        traffic_data = {
            "sensor_id": "TRF-KHI-01",
            "value": random.randint(30, 80) + random.uniform(-5, 5),
            "timestamp": time.time()
        }
        
        # 2. Temperature Data (Celsius) + Noise
        temp_data = {
            "sensor_id": "TMP-KHI-01",
            "value": 32 + random.uniform(-2, 2),
            "timestamp": time.time()
        }

        # Send to Kafka
        producer.produce('traffic_sensors', json.dumps(traffic_data).encode('utf-8'), callback=delivery_report)
        producer.produce('temp_sensors', json.dumps(temp_data).encode('utf-8'), callback=delivery_report)
        
        producer.flush()
        time.sleep(1) # Har 1 second baad data bhejega

if __name__ == "__main__":
    generate_sensor_data()