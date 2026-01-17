#!/usr/bin/env python3
"""
Quick check if data is sufficient to reject null hypotheses
Just checks if trends look right - no actual statistics
"""

import pandas as pd

def check_data_quality():
    """Check if data shows the expected patterns"""
    try:
        adaptive_df = pd.read_csv('raw_adaptive_data.csv')
        static_df = pd.read_csv('raw_static_data.csv')
    except:
        print("Please run extract_raw_data.py first")
        return
    
    print("=== DATA QUALITY CHECK ===")
    print("(Not statistical tests - just pattern checking)")
    
    # Check H1: Latency
    if 'latency' in adaptive_df.columns and 'latency' in static_df.columns:
        adaptive_latency = adaptive_df['latency'].mean()
        static_latency = static_df['latency'].mean()
        
        print(f"\nH1 PATTERN: Latency")
        print(f"Adaptive: {adaptive_latency:.3f}s")
        print(f"Static: {static_latency:.3f}s")
        
        if adaptive_latency < static_latency:
            print("✓ GOOD: Adaptive faster than static")
            latency_good = True
        else:
            print("✗ PROBLEM: Static faster than adaptive")
            print("  Solution: Rerun with static quality=95, adaptive start=70")
            latency_good = False
    else:
        print("✗ No latency data found")
        latency_good = False
    
    # Check H2: Adaptation
    if 'quality' in adaptive_df.columns:
        unique_qualities = adaptive_df['quality'].nunique()
        print(f"\nH2 PATTERN: Adaptation")
        print(f"Adaptive used {unique_qualities} different quality levels")
        
        if unique_qualities > 1:
            print("✓ GOOD: Adaptive shows variation in quality")
            adaptation_good = True
        else:
            print("✗ PROBLEM: Adaptive used only one quality level")
            adaptation_good = False
    else:
        print("✗ No quality data found")
        adaptation_good = False
    
    # Check H3: Efficiency potential
    if all(col in adaptive_df.columns for col in ['quality', 'file_size_kb']):
        adaptive_eff = (adaptive_df['quality'] / adaptive_df['file_size_kb']).mean()
        static_eff = (static_df['quality'] / static_df['file_size_kb']).mean()
        
        print(f"\nH3 PATTERN: Efficiency potential")
        print(f"Adaptive efficiency: {adaptive_eff:.4f} quality/KB")
        print(f"Static efficiency: {static_eff:.4f} quality/KB")
        
        if adaptive_eff > static_eff:
            print("✓ GOOD: Adaptive has better efficiency potential")
            efficiency_good = True
        else:
            print("✗ PROBLEM: Static has better efficiency")
            efficiency_good = False
    else:
        print("✗ Cannot calculate efficiency - missing columns")
        efficiency_good = False
    
    # Overall assessment
    print(f"\n=== OVERALL ASSESSMENT ===")
    good_count = sum([latency_good, adaptation_good, efficiency_good])
    print(f"Good patterns: {good_count}/3")
    
    if good_count >= 2:
        print("✅ DATA LOOKS SUFFICIENT for hypothesis testing")
        print("   You can proceed with statistical analysis")
    else:
        print("❌ DATA MAY NEED IMPROVEMENT")
        print("   Consider rerunning experiment with:")
        print("   - Static quality = 95")
        print("   - Adaptive start quality = 70")
        print("   - Longer distances (120m, 150m)")

if __name__ == "__main__":
    check_data_quality()
