#!/bin/bash

# run_experiment.sh - Balanced Swarm Compression Testing

echo "==========================================="
echo "Swarm-Aware Adaptive Compression Experiment"
echo "==========================================="

# Configuration
EXPERIMENT_DIR="/home/tanayjoshi/experiment"
SERVER_HOST="localhost"
SERVER_PORT="9000"
TEST_IMAGE="test.jpg"
TRANSMISSIONS_PER_DRONE=20  # Fixed number for balanced data
LOG_DIR="experiment_logs"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")

cd $EXPERIMENT_DIR

# Create clean log directory
rm -rf $LOG_DIR
mkdir -p $LOG_DIR

echo "Experiment started at: $(date)"
echo "Timestamp: $TIMESTAMP"

# Function to cleanup background processes
cleanup() {
    echo "Cleaning up processes..."
    kill $SERVER_PID 2>/dev/null
    pkill -f "python3 drone_client.py" 2>/dev/null
    sudo tc qdisc del dev lo root 2>/dev/null || true
}

# Set trap to cleanup on exit
trap cleanup EXIT

# Function to run balanced test scenario
run_balanced_test() {
    local test_name=$1
    local network_condition=$2
    local total_drones=$3
    
    echo ""
    echo "=== Running Test: $test_name ==="
    echo "Network condition: $network_condition"
    echo "Total drones: $total_drones"
    
    # Clean previous logs
    rm -f send_log.csv
    rm -rf received
    mkdir -p received
    
    # Start server
    echo "Starting server..."
    python3 server.py > $LOG_DIR/server_${test_name}_${TIMESTAMP}.log 2>&1 &
    SERVER_PID=$!
    sleep 3
    
    # Apply network conditions
    echo "Applying $network_condition network conditions..."
    sudo tc qdisc del dev lo root 2>/dev/null || true
    case $network_condition in
        "good")
            sudo tc qdisc add dev lo root netem delay 20ms rate 10mbit
            ;;
        "moderate")
            sudo tc qdisc add dev lo root netem delay 50ms rate 2mbit
            ;;
        "poor")
            sudo tc qdisc add dev lo root netem delay 100ms loss 2% rate 1mbit
            ;;
    esac
    
    # Start drones - balanced mix of adaptive and static
    echo "Starting $total_drones drones..."
    for ((i=1; i<=total_drones; i++)); do
        if [ $((i % 2)) -eq 0 ]; then
            # Even drones use adaptive compression
            python3 drone_client.py --server $SERVER_HOST --adaptive --drone-id $i --total-drones $total_drones >> $LOG_DIR/drone${i}_adaptive_${test_name}_${TIMESTAMP}.log 2>&1 &
            echo "Started adaptive drone $i"
        else
            # Odd drones use static compression
            python3 drone_client.py --server $SERVER_HOST --quality 80 --drone-id $i --total-drones $total_drones >> $LOG_DIR/drone${i}_static_${test_name}_${TIMESTAMP}.log 2>&1 &
            echo "Started static drone $i"
        fi
    done
    
    # Wait for all transmissions to complete
    echo "Waiting for transmissions to complete..."
    sleep $((TRANSMISSIONS_PER_DRONE * 2 * total_drones + 10))
    
    # Stop processes
    cleanup
    sleep 2
    
    # Backup logs
    cp send_log.csv $LOG_DIR/send_${test_name}_${TIMESTAMP}.csv 2>/dev/null || true
    cp -r received $LOG_DIR/received_${test_name}_${TIMESTAMP} 2>/dev/null || true
    
    echo "Completed: $test_name"
}

# Check if test image exists
if [ ! -f "$TEST_IMAGE" ]; then
    echo "Creating test image..."
    python3 -c "
from PIL import Image
import numpy as np
img_array = np.random.randint(0, 255, (1024, 768, 3), dtype=np.uint8)
img = Image.fromarray(img_array)
img.save('$TEST_IMAGE', quality=95)
print('Created test image: $TEST_IMAGE')
"
fi

# Run balanced test scenarios
echo "Starting balanced test scenarios..."

# Scenario 1: Good network, 4 drones (2 adaptive, 2 static)
run_balanced_test "good_network" "good" 4

# Scenario 2: Moderate network, 4 drones (2 adaptive, 2 static)  
run_balanced_test "moderate_network" "moderate" 4

# Scenario 3: Poor network, 4 drones (2 adaptive, 2 static)
run_balanced_test "poor_network" "poor" 4

# Scenario 4: Mixed network conditions with 6 drones (3 adaptive, 3 static)
echo ""
echo "=== Running Mixed Network Test ==="
run_balanced_test "mixed_network" "moderate" 6

# Final cleanup
cleanup

echo ""
echo "==========================================="
echo "Experiment completed at: $(date)"
echo "Total transmissions: approximately $((20 * 4 * 3 + 20 * 6))"
echo "Logs saved in: $LOG_DIR"
echo "Timestamp: $TIMESTAMP"
echo "==========================================="

# Run analysis
echo ""
echo "Running data analysis..."
python3 analyze_results.py
python3 image_quality.py

echo ""
echo "Experiment complete! Check the following files:"
echo "- compression_comparison.png (graphs)"
echo "- quality_analysis.png (quality metrics)"
echo "- detailed_analysis_results.csv (raw data)"
echo "- experiment_logs/ (detailed logs)"
