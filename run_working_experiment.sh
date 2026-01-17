#!/bin/bash

# Working experiment with PROPER fixes for UDP and adaptation

echo "=== RUNNING WORKING EXPERIMENT ==="
echo "Using drone_client_working.py with UDP fixes and guaranteed adaptation"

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

# Use the WORKING drone client
echo "Starting drones with WORKING adaptive compression:"
echo "  Adaptive: Starts at Q60, GUARANTEED to adapt"
echo "  Static: Uses Q95 (high quality)"

python3 drone_client_working.py --adaptive --drone-id 1 --total-drones 3 --distance 120 &
ADAPTIVE1_PID=$!
python3 drone_client_working.py --adaptive --drone-id 2 --total-drones 3 --distance 150 &
ADAPTIVE2_PID=$!
python3 drone_client_working.py --quality 95 --drone-id 3 --total-drones 3 --distance 120 &
STATIC_PID=$!

echo "Experiment running for 60 seconds..."
echo "Watch the adaptation messages carefully!"

# Wait 60 seconds
sleep 60

# Stop everything
echo "Stopping experiment..."
kill $ADAPTIVE1_PID $ADAPTIVE2_PID $STATIC_PID $SERVER_PID 2>/dev/null

echo "Working experiment complete!"
echo "Now checking if adaptation worked..."
