#!/usr/bin/env python3
"""
Diagnose why adaptive compression isn't adapting
"""

import pandas as pd

def diagnose_adaptation_issue():
    """Figure out why adaptive isn't changing quality"""
    try:
        adaptive_df = pd.read_csv('perfect_adaptive_data.csv')
        print("=== ADAPTATION DIAGNOSIS ===")
        print(f"Total adaptive trials: {len(adaptive_df)}")
        print(f"Unique qualities used: {adaptive_df['quality'].nunique()}")
        print(f"Quality values: {sorted(adaptive_df['quality'].unique())}")
        
        if adaptive_df['quality'].nunique() == 1:
            print("\n❌ CRITICAL ISSUE: Adaptive compression is NOT adapting!")
            print("   It's using the same quality level for all transmissions")
            print("\nPossible causes:")
            print("1. Network conditions are too stable (RTT doesn't vary)")
            print("2. Adaptation thresholds are too wide")
            print("3. Drone client adaptation logic isn't working")
            print("4. All drones are starting at same distance/conditions")
            
        # Check distances to see if conditions varied
        print(f"\nDistance range: {adaptive_df['distance'].min():.1f}m to {adaptive_df['distance'].max():.1f}m")
        print(f"Latency range: {adaptive_df['latency'].min():.3f}s to {adaptive_df['latency'].max():.3f}s")
        
    except FileNotFoundError:
        print("No data file found")

if __name__ == "__main__":
    diagnose_adaptation_issue()
