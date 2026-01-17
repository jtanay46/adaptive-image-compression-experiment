#!/bin/bash
# run_optimized_experiment.sh

cd ~/experiment

# Clean previous data
rm -f optimized_send_log.csv
rm -rf received
mkdir -p received

# Start server
python3 server.py &
SERVER_PID=$!
sleep 3

# Apply realistic network conditions
sudo tc qdisc add dev lo root netem delay 30ms rate 5mbit

# Start OPTIMIZED drone swarm (3 adaptive, 3 static)
echo "Starting OPTIMIZED performance test..."
python3 drone_client_optimized.py --adaptive --drone-id 1 --total-drones 6 &
python3 drone_client_optimized.py --quality 80 --drone-id 2 --total-drones 6 &
python3 drone_client_optimized.py --adaptive --drone-id 3 --total-drones 6 &
python3 drone_client_optimized.py --quality 80 --drone-id 4 --total-drones 6 &
python3 drone_client_optimized.py --adaptive --drone-id 5 --total-drones 6 &
python3 drone_client_optimized.py --quality 80 --drone-id 6 --total-drones 6 &

# Wait for completion
sleep 300

# Cleanup
pkill -f "python3 drone_client_optimized.py"
kill $SERVER_PID
sudo tc qdisc del dev lo root

echo "OPTIMIZED experiment complete!"
echo "Data saved to optimized_send_log.csv"
