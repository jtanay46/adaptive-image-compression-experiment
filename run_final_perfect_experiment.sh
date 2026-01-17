#!/bin/bash

# FINAL PERFECT experiment with equal trials and proper static quality

echo "=== RUNNING FINAL PERFECT EXPERIMENT ==="
echo "Goal: 30+ trials each, static at Q95, adaptive adapting"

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

# Use the WORKING drone client but with smaller image
echo "Creating smaller test image to avoid UDP issues..."
python3 create_small_test_image.py

echo "Starting drones for FINAL experiment:"
echo "  Adaptive: Starts at Q60, adapts dynamically"
echo "  Static: Uses Q95 (proper high quality)"
echo "  Running for 3 minutes to get 30+ trials each"

python3 drone_client_working.py --adaptive --drone-id 1 --total-drones 3 --distance 120 &
ADAPTIVE1_PID=$!
python3 drone_client_working.py --adaptive --drone-id 2 --total-drones 3 --distance 150 &
ADAPTIVE2_PID=$!
python3 drone_client_working.py --quality 95 --drone-id 3 --total-drones 3 --distance 120 &
STATIC_PID=$!

echo "Experiment running for 3 minutes..."
echo "This should give us 30+ trials for each compression type"

# Wait 3 minutes for plenty of transmissions
sleep 180

# Stop everything
echo "Stopping experiment..."
kill $ADAPTIVE1_PID $ADAPTIVE2_PID $STATIC_PID $SERVER_PID 2>/dev/null

echo "Final perfect experiment complete!"
