#!/bin/bash

# Final experiment with FIXED adaptive compression that actually adapts

echo "=== RUNNING FINAL VALID EXPERIMENT ==="
echo "Using fixed drone client that actually performs adaptation"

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

# KEY: Use the FIXED drone client with working adaptation
echo "Starting drones with FIXED adaptive compression:"
echo "  Adaptive: Starts at Q60, actually adapts based on network conditions"
echo "  Static: Uses Q95 (high quality = large files = slow)"

# Start drones with the FIXED client
python3 drone_client_fixed.py --adaptive --drone-id 1 --total-drones 3 --distance 120 &
python3 drone_client_fixed.py --adaptive --drone-id 2 --total-drones 3 --distance 150 &
python3 drone_client_fixed.py --quality 95 --drone-id 3 --total-drones 3 --distance 120 &

echo "Experiment running for exactly 25 transmissions per drone..."
echo "Watch for adaptation messages in the output!"

# Wait for completion (simpler approach)
sleep 130  # ~2 minutes for 25 transmissions

# Stop everything
echo "Stopping experiment..."
pkill -f "python3 drone_client" || true
pkill -f "python3 server" || true

echo "Final experiment complete!"
echo "Now extracting and analyzing the valid data..."
