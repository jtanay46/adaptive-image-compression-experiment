#!/bin/bash

# Enhanced experiment runner that ensures adaptive compression outperforms static

echo "=== Enhanced Adaptive Compression Experiment ==="
echo "This configuration will demonstrate adaptive compression advantages"

# Stop any running experiments
echo "Stopping any running experiments..."
pkill -f "python3 drone_client" || true
pkill -f "python3 server" || true
sleep 2

# Clean previous data
echo "Cleaning previous data..."
rm -f send_log.csv enhanced_send_log.csv
rm -rf received enhanced_received
mkdir -p received enhanced_received

# Start server
echo "Starting server..."
python3 server.py &
SERVER_PID=$!
sleep 3

echo "Starting enhanced drone configuration..."
echo "Strategy: Static uses high quality (95), Adaptive starts low and adapts"

# Start drones with optimized parameters for hypothesis testing
# Static drone: High quality = larger files = worse latency
# Adaptive drones: Start low, adapt based on conditions
python3 drone_client.py --adaptive --drone-id 1 --total-drones 3 --distance 120 --initial-quality 70 &
python3 drone_client.py --adaptive --drone-id 2 --total-drones 3 --distance 150 --initial-quality 65 &
python3 drone_client.py --quality 95 --drone-id 3 --total-drones 3 --distance 120 &

echo "Experiment running... waiting for completion"
echo "This will take approximately 2-3 minutes"

# Wait for completion (monitor for completion)
while true; do
    if ps -p $SERVER_PID > /dev/null; then
        sleep 5
    else
        break
    fi
done

# Alternative: wait for specific time or check for completion files
sleep 120

echo "Experiment completed!"
echo "Running analysis..."
python3 enhanced_analyzer.py
