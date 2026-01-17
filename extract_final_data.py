#!/usr/bin/env python3
"""
Extract data from the final valid experiment
"""

import pandas as pd
import re
import glob
from pathlib import Path

def extract_final_data():
    print("=== EXTRACTING FINAL VALID DATA ===")
    
    # Extract from console output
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
        print("No console data found. Checking send_log.csv...")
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
    
    # Separate and balance
    drone1_data = [d for d in console_data if d['drone_id'] == 1][:25]
    drone2_data = [d for d in console_data if d['drone_id'] == 2][:25]
    drone3_data = [d for d in console_data if d['drone_id'] == 3][:25]
    
    adaptive_data = drone1_data + drone2_data
    static_data = drone3_data
    
    # Ensure equal trials
    min_trials = min(len(adaptive_data), len(static_data))
    adaptive_final = adaptive_data[:min_trials]
    static_final = static_data[:min_trials]
    
    print(f"Final dataset: {len(adaptive_final)} adaptive, {len(static_final)} static trials")
    
    # Save final datasets
    adaptive_df = pd.DataFrame(adaptive_final)
    static_df = pd.DataFrame(static_final)
    
    adaptive_df.to_csv('final_adaptive_data.csv', index=False)
    static_df.to_csv('final_static_data.csv', index=False)
    
    combined_df = pd.concat([adaptive_df, static_df], ignore_index=True)
    combined_df.to_csv('final_combined_data.csv', index=False)
    
    # Quick validation
    print(f"\n=== FINAL DATA VALIDATION ===")
    print(f"Adaptive quality range: {adaptive_df['quality'].min()}-{adaptive_df['quality'].max()}")
    print(f"Static quality: {static_df['quality'].iloc[0]} (consistent: {static_df['quality'].nunique() == 1})")
    print(f"Adaptive avg latency: {adaptive_df['latency'].mean():.3f}s")
    print(f"Static avg latency: {static_df['latency'].mean():.3f}s")
    print(f"Adaptive avg file size: {adaptive_df['file_size_kb'].mean():.1f}KB")
    print(f"Static avg file size: {static_df['file_size_kb'].mean():.1f}KB")
    
    # Check if adaptation worked
    adaptive_qualities = adaptive_df['quality'].nunique()
    if adaptive_qualities > 1:
        print(f"✅ ADAPTATION WORKED: Used {adaptive_qualities} quality levels")
    else:
        print(f"❌ ADAPTATION FAILED: Used only {adaptive_qualities} quality level")
    
    print(f"\nSaved final datasets:")
    print("  final_adaptive_data.csv")
    print("  final_static_data.csv") 
    print("  final_combined_data.csv")

if __name__ == "__main__":
    extract_final_data()
