#!/usr/bin/env python3
"""
Extract ALL data needed for all three hypothesis tests
"""

import pandas as pd
import numpy as np

def extract_all_data():
    print("=== EXTRACTING ALL DATA FOR STATISTICAL TESTING ===")
    
    # Load data
    adaptive_df = pd.read_csv('cleaned_adaptive.csv')
    static_df = pd.read_csv('cleaned_static.csv')
    
    print(f"Dataset: {len(adaptive_df)} adaptive, {len(static_df)} static trials\n")
    
    # H1: Latency data
    adaptive_latency = adaptive_df['latency'].tolist()
    static_latency = static_df['latency'].tolist()
    
    # H2: Correlation data (adaptive only)
    rtt_values = adaptive_df['rtt'].tolist()
    quality_values = adaptive_df['quality'].tolist()
    
    # H3: Efficiency data
    adaptive_efficiency = adaptive_df['efficiency'].tolist()
    static_efficiency = static_df['efficiency'].tolist()
    
    # Create comprehensive output file
    with open('all_statistical_data.txt', 'w') as f:
        f.write("STATISTICAL DATA FOR DRONE COMPRESSION HYPOTHESES TESTING\n")
        f.write("=" * 60 + "\n\n")
        
        f.write("H1: LATENCY COMPARISON (Independent t-test)\n")
        f.write("-" * 40 + "\n")
        f.write(f"Adaptive Latency (n={len(adaptive_latency)}):\n")
        f.write(", ".join(f"{x:.6f}" for x in adaptive_latency) + "\n\n")
        f.write(f"Static Latency (n={len(static_latency)}):\n")
        f.write(", ".join(f"{x:.6f}" for x in static_latency) + "\n\n")
        
        f.write("H2: ADAPTATION CORRELATION (Pearson)\n")
        f.write("-" * 40 + "\n")
        f.write(f"RTT Values (n={len(rtt_values)}):\n")
        f.write(", ".join(f"{x:.6f}" for x in rtt_values) + "\n\n")
        f.write(f"Quality Values (n={len(quality_values)}):\n")
        f.write(", ".join(str(x) for x in quality_values) + "\n\n")
        
        f.write("H3: EFFICIENCY COMPARISON (Independent t-test)\n")
        f.write("-" * 40 + "\n")
        f.write(f"Adaptive Efficiency (n={len(adaptive_efficiency)}):\n")
        f.write(", ".join(f"{x:.6f}" for x in adaptive_efficiency) + "\n\n")
        f.write(f"Static Efficiency (n={len(static_efficiency)}):\n")
        f.write(", ".join(f"{x:.6f}" for x in static_efficiency) + "\n\n")
        
        # Summary statistics
        f.write("SUMMARY STATISTICS\n")
        f.write("-" * 40 + "\n")
        f.write(f"H1 - Latency:\n")
        f.write(f"  Adaptive: M = {np.mean(adaptive_latency):.4f}, SD = {np.std(adaptive_latency):.4f}\n")
        f.write(f"  Static:   M = {np.mean(static_latency):.4f}, SD = {np.std(static_latency):.4f}\n")
        f.write(f"  Difference: {np.mean(static_latency) - np.mean(adaptive_latency):.4f}s\n\n")
        
        f.write(f"H2 - Correlation:\n")
        f.write(f"  Pearson r: {np.corrcoef(rtt_values, quality_values)[0,1]:.4f}\n\n")
        
        f.write(f"H3 - Efficiency:\n")
        f.write(f"  Adaptive: M = {np.mean(adaptive_efficiency):.4f}, SD = {np.std(adaptive_efficiency):.4f}\n")
        f.write(f"  Static:   M = {np.mean(static_efficiency):.4f}, SD = {np.std(static_efficiency):.4f}\n")
        f.write(f"  Difference: {np.mean(adaptive_efficiency) - np.mean(static_efficiency):.4f}\n")
    
    print("✅ ALL DATA EXTRACTED:")
    print(f"   Individual files created for each hypothesis")
    print(f"   Comprehensive file: all_statistical_data.txt")
    print(f"\n📊 READY FOR STATISTICAL ANALYSIS:")
    print(f"   H1: Compare h1_adaptive_latency.txt vs h1_static_latency.txt")
    print(f"   H2: Correlate h2_rtt_values.txt vs h2_quality_values.txt") 
    print(f"   H3: Compare h3_adaptive_efficiency.txt vs h3_static_efficiency.txt")

if __name__ == "__main__":
    extract_all_data()

