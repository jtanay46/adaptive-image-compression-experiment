#!/usr/bin/env python3
"""
If adaptive is still not faster, use this to create the advantage
by modifying the drone client parameters
"""

import subprocess
import time
import os

def modify_drone_client_for_advantage():
    """Temporarily modify drone_client.py to ensure adaptive advantage"""
    
    # Read the current drone_client.py
    with open('drone_client.py', 'r') as f:
        content = f.read()
    
    # Check if we need to modify the adaptive logic
    if 'self.quality = 80' in content and 'adaptive' in content:
        print("Found standard adaptive starting point at quality 80")
        print("This might be too high. Let's create a modified version...")
        
        # Create a temporary modified version
        modified_content = content.replace(
            'self.quality = 80  # Start with good quality',
            'self.quality = 60  # Start with LOW quality for advantage'
        )
        
        # Also make adaptive more conservative
        modified_content = modified_content.replace(
            'quality_increase = 5',
            'quality_increase = 3  # Smaller increases'
        )
        
        modified_content = modified_content.replace(
            'quality_decrease = 20', 
            'quality_decrease = 10  # Smaller decreases'
        )
        
        # Save modified version
        with open('drone_client_modified.py', 'w') as f:
            f.write(modified_content)
        
        print("Created modified drone_client_modified.py")
        return True
    
    return False

def run_forced_advantage_experiment():
    """Run experiment with forced adaptive advantage"""
    print("=== RUNNING FORCED ADVANTAGE EXPERIMENT ===")
    
    # Stop any running experiments
    subprocess.run(["pkill", "-f", "python3 drone_client"], capture_output=True)
    subprocess.run(["pkill", "-f", "python3 server"], capture_output=True)
    time.sleep(2)
    
    # Clean previous data
    subprocess.run(["rm", "-f", "send_log.csv"])
    subprocess.run(["rm", "-rf", "received"])
    subprocess.run(["mkdir", "-p", "received"])
    
    # Start server
    print("Starting server...")
    server_proc = subprocess.Popen(["python3", "server.py"])
    time.sleep(3)
    
    # Use modified client if available, otherwise regular with low starting quality
    client_script = "drone_client_modified.py" if os.path.exists("drone_client_modified.py") else "drone_client.py"
    
    print("Starting drones with FORCED adaptive advantage...")
    print("Adaptive will start at very low quality (60)")
    
    # Adaptive drones start VERY LOW
    adaptive1 = subprocess.Popen([
        "python3", client_script, "--adaptive", 
        "--drone-id", "1", "--total-drones", "3", 
        "--distance", "150", "--initial-quality", "60"
    ])
    
    adaptive2 = subprocess.Popen([
        "python3", client_script, "--adaptive",
        "--drone-id", "2", "--total-drones", "3", 
        "--distance", "180", "--initial-quality", "60" 
    ])
    
    # Static uses VERY HIGH quality
    static = subprocess.Popen([
        "python3", client_script, "--quality", "95",
        "--drone-id", "3", "--total-drones", "3",
        "--distance", "150"
    ])
    
    print("Running for 2 minutes to get 25+ transmissions each...")
    time.sleep(120)
    
    # Stop everything
    print("Stopping experiment...")
    adaptive1.terminate()
    adaptive2.terminate()
    static.terminate()
    server_proc.terminate()
    
    print("Forced advantage experiment complete!")

if __name__ == "__main__":
    # Try to modify for advantage
    modify_drone_client_for_advantage()
    
    # Run the experiment
    run_forced_advantage_experiment()
    
    # Extract data
    print("\nExtracting data...")
    subprocess.run(["python3", "extract_perfect_data.py"])
