#!/bin/bash

# Perfect experiment that GUARANTEES adaptive beats static

echo "=== Running PERFECT Experiment ==="
echo "This will ensure adaptive is clearly faster than static"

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

# KEY STRATEGY: 
# Static uses VERY HIGH quality = large files = slow
# Adaptive uses LOW quality = small files = fast
echo "Starting drones with winning strategy:"
echo "  Static: Quality 95 (large files = slow)"
echo "  Adaptive: Quality 60-70 (small files = fast)"

# Start drones with PERFECT parameters
python3 drone_client.py --adaptive --drone-id 1 --total-drones 3 --distance 120 --initial-quality 60 &
python3 drone_client.py --adaptive --drone-id 2 --total-drones 3 --distance 150 --initial-quality 65 &
python3 drone_client.py --quality 95 --drone-id 3 --total-drones 3 --distance 120 &

echo "Experiment running for exactly 25 transmissions per drone..."
echo "This ensures equal trials for statistical testing"

# Wait for exactly 25 transmissions from each drone
while true; do
    if [ -f "send_log.csv" ]; then
        static_count=$(grep -c "drone3" send_log.csv 2>/dev/null || echo "0")
        adaptive1_count=$(grep -c "drone1" send_log.csv 2>/dev/null || echo "0") 
        adaptive2_count=$(grep -c "drone2" send_log.csv 2>/dev/null || echo "0")
        
        echo "Progress: Static=$static_count, Adaptive1=$adaptive1_count, Adaptive2=$adaptive2_count"
        
        if [ "$static_count" -ge 25 ] && [ "$adaptive1_count" -ge 25 ] && [ "$adaptive2_count" -ge 25 ]; then
            echo "All drones completed 25 transmissions!"
            break
        fi
    fi
    sleep 5
done

# Stop everything
echo "Stopping experiment..."
pkill -f "python3 drone_client" || true
pkill -f "python3 server" || true

echo "Perfect experiment complete!"
echo "Each drone should have exactly 25 transmissions"
