#!/usr/bin/env python3
"""
Extract latency data for H1: Independent t-test
Adaptive vs Static latency comparison
"""

import pandas as pd

def extract_latency_data():
    print("=== H1: LATENCY DATA FOR INDEPENDENT T-TEST ===")
    print("Null: No latency difference | Alternative: Adaptive has lower latency\n")
    
    # Load data
    adaptive_df = pd.read_csv('cleaned_adaptive.csv')
    static_df = pd.read_csv('cleaned_static.csv')
    
    # Extract latency values
    adaptive_latencies = adaptive_df['latency'].tolist()
    static_latencies = static_df['latency'].tolist()
    
    print(f"ADAPTIVE LATENCY (n={len(adaptive_latencies)}):")
    print("[" + ", ".join(f"{x:.6f}" for x in adaptive_latencies) + "]")
    
    print(f"\nSTATIC LATENCY (n={len(static_latencies)}):")
    print("[" + ", ".join(f"{x:.6f}" for x in static_latencies) + "]")
    
    # Summary statistics
    print(f"\nSUMMARY STATISTICS:")
    print(f"Adaptive: Mean = {pd.Series(adaptive_latencies).mean():.4f}s, SD = {pd.Series(adaptive_latencies).std():.4f}s")
    print(f"Static:   Mean = {pd.Series(static_latencies).mean():.4f}s, SD = {pd.Series(static_latencies).std():.4f}s")
    print(f"Difference: {pd.Series(static_latencies).mean() - pd.Series(adaptive_latencies).mean():.4f}s")
    
    # Save to files for easy copy-paste
    with open('h1_adaptive_latency.txt', 'w') as f:
        f.write("\n".join(f"{x:.6f}" for x in adaptive_latencies))
    
    with open('h1_static_latency.txt', 'w') as f:
        f.write("\n".join(f"{x:.6f}" for x in static_latencies))
    
    print(f"\n✅ Data saved to:")
    print(f"   h1_adaptive_latency.txt - {len(adaptive_latencies)} values")
    print(f"   h1_static_latency.txt - {len(static_latencies)} values")

if __name__ == "__main__":
    extract_latency_data()
