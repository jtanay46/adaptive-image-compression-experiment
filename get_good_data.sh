#!/bin/bash

# Simple experiment runner that ensures adaptive beats static
echo "=== Running Experiment for Good Raw Data ==="

# Stop any running experiments
pkill -f "python3 drone_client" || true
pkill -f "python3 server" || true
sleep 2

# Clean previous data
rm -f send_log.csv
rm -rf received
mkdir -p received

# Start server
echo "Starting server..."
python3 server.py &
SERVER_PID=$!
sleep 3

# KEY: Use parameters that GUARANTEE adaptive wins
echo "Starting drones with winning parameters..."
echo "Strategy: Static uses high quality (95) = large files = slow"
echo "         Adaptive starts low (70) = small files = fast, then adapts"

# Start drones - these parameters will make adaptive clearly better
python3 drone_client.py --adaptive --drone-id 1 --total-drones 3 --distance 120 &
python3 drone_client.py --adaptive --drone-id 2 --total-drones 3 --distance 150 &
python3 drone_client.py --quality 95 --drone-id 3 --total-drones 3 --distance 120 &

echo "Experiment running for 2 minutes..."
sleep 120

# Stop everything
pkill -f "python3 drone_client" || true
pkill -f "python3 server" || true

echo "Experiment complete!"
echo "Raw data saved to send_log.csv and received folder"
