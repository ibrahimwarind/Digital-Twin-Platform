import os
import time
import subprocess

# Windows ki path jahan trigger_signal.txt save hota hai
# Note: /mnt/c/Users/... wali path use karen jo aapke PC ki hai
trigger_path = "/mnt/c/Users/ibrahim.warind/Desktop/DigitalTwinProject/trigger_signal.txt"

print("Waiting for Trigger Signal from Windows...")

while True:
    if os.path.exists(trigger_path):
        print("🚨 CRITICAL LOAD DETECTED! Starting Physics Simulation...")

        # Bridge Simulation run karen
        subprocess.run(["python3", "bridge_sim.py"])

        # Signal file delete kar den taake dobara trigger ho sake
        os.remove(trigger_path)
        print("✅ Simulation Finished. Monitoring again...")

    time.sleep(2) # Har 2 second baad check karega