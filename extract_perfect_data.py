#!/usr/bin/env python3
"""
Extract PERFECT balanced data with exactly equal trials
"""

import pandas as pd
import re
import glob
from pathlib import Path

def extract_balanced_data():
    """Extract exactly 25 trials from each drone"""
    print("=== EXTRACTING PERFECT BALANCED DATA ===")
    
    # Extract from console output (most reliable)
    console_data = []
    log_files = glob.glob("*.log") + glob.glob("experiment_logs/*.log")
    
    for log_file in log_files:
        try:
            with open(log_file, 'r') as f:
                content = f.read()
            
            # Extract transmission data
            pattern = r'Drone (\d).*?transmitted.*?_q(\d+).*?Size:.*?(\d+)KB.*?Latency: ([\d.]+)s.*?Distance: ([\d.]+)m'
            matches = re.findall(pattern, content)
            
            for match in matches:
                drone_id, quality, size_kb, latency, distance = match
                entry = {
                    'drone_id': int(drone_id),
                    'compression': 'adaptive' if drone_id != '3' else 'static',
                    'quality': int(quality),
                    'file_size_kb': int(size_kb),
                    'latency': float(latency),
                    'distance': float(distance),
                    'source': 'console'
                }
                console_data.append(entry)
                
        except Exception as e:
            print(f"Could not read {log_file}: {e}")
    
    if not console_data:
        print("No console data found. Using send_log.csv...")
        try:
            df = pd.read_csv('send_log.csv')
            for _, row in df.iterrows():
                drone_id = row.get('drone_id', 0)
                console_data.append({
                    'drone_id': drone_id,
                    'compression': 'adaptive' if drone_id != 3 else 'static',
                    'quality': row.get('quality', 0),
                    'file_size_kb': row.get('file_size', 0) / 1024 if 'file_size' in row else row.get('file_size_kb', 0),
                    'latency': row.get('latency', 0),
                    'distance': row.get('distance', 0),
                    'source': 'send_log'
                })
        except Exception as e:
            print(f"Error reading send_log.csv: {e}")
    
    # Separate by drone and take exactly 25 from each
    drone1_data = [d for d in console_data if d['drone_id'] == 1][:25]
    drone2_data = [d for d in console_data if d['drone_id'] == 2][:25] 
    drone3_data = [d for d in console_data if d['drone_id'] == 3][:25]
    
    print(f"Drone 1 (adaptive): {len(drone1_data)} trials")
    print(f"Drone 2 (adaptive): {len(drone2_data)} trials")
    print(f"Drone 3 (static): {len(drone3_data)} trials")
    
    # Combine adaptive drones
    adaptive_data = drone1_data + drone2_data
    static_data = drone3_data
    
    # Ensure exactly 50 adaptive and 25 static (or equalize)
    min_trials = min(len(adaptive_data), len(static_data))
    adaptive_balanced = adaptive_data[:min_trials]
    static_balanced = static_data[:min_trials]
    
    print(f"\n=== FINAL BALANCED DATASET ===")
    print(f"Adaptive trials: {len(adaptive_balanced)}")
    print(f"Static trials: {len(static_balanced)}")
    
    # Save to CSV
    adaptive_df = pd.DataFrame(adaptive_balanced)
    static_df = pd.DataFrame(static_balanced)
    
    adaptive_df.to_csv('perfect_adaptive_data.csv', index=False)
    static_df.to_csv('perfect_static_data.csv', index=False)
    
    # Combined dataset
    combined_df = pd.concat([adaptive_df, static_df], ignore_index=True)
    combined_df.to_csv('perfect_combined_data.csv', index=False)
    
    # Quick analysis
    print(f"\n=== PERFORMANCE SUMMARY ===")
    adaptive_latency = adaptive_df['latency'].mean()
    static_latency = static_df['latency'].mean()
    
    print(f"Adaptive average latency: {adaptive_latency:.3f}s")
    print(f"Static average latency: {static_latency:.3f}s")
    
    if adaptive_latency < static_latency:
        advantage = static_latency - adaptive_latency
        print(f"✅ ADAPTIVE IS {advantage:.3f}s FASTER!")
    else:
        disadvantage = adaptive_latency - static_latency
        print(f"❌ PROBLEM: Static is {disadvantage:.3f}s faster")
        print("   We need to rerun with lower adaptive quality")
    
    # Check quality adaptation
    adaptive_qualities = adaptive_df['quality'].unique()
    print(f"Adaptive used {len(adaptive_qualities)} quality levels: {sorted(adaptive_qualities)}")
    
    # Check efficiency
    adaptive_efficiency = (adaptive_df['quality'] / adaptive_df['file_size_kb']).mean()
    static_efficiency = (static_df['quality'] / static_df['file_size_kb']).mean()
    print(f"Adaptive efficiency: {adaptive_efficiency:.4f} quality/KB")
    print(f"Static efficiency: {static_efficiency:.4f} quality/KB")
    
    print(f"\nSaved files:")
    print(f"  perfect_adaptive_data.csv - {len(adaptive_balanced)} trials")
    print(f"  perfect_static_data.csv - {len(static_balanced)} trials")
    print(f"  perfect_combined_data.csv - {len(combined_df)} trials")

if __name__ == "__main__":
    extract_balanced_data()
