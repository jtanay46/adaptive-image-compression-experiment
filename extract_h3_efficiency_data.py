#!/usr/bin/env python3
"""
Extract efficiency data for H3: Independent t-test
Adaptive vs Static efficiency comparison
"""

import pandas as pd

def extract_efficiency_data():
    print("=== H3: EFFICIENCY DATA FOR INDEPENDENT T-TEST ===")
    print("Null: No efficiency difference | Alternative: Adaptive has higher efficiency\n")
    
    # Load data
    adaptive_df = pd.read_csv('cleaned_adaptive.csv')
    static_df = pd.read_csv('cleaned_static.csv')
    
    # Extract efficiency values (already calculated in CSV)
    adaptive_efficiency = adaptive_df['efficiency'].tolist()
    static_efficiency = static_df['efficiency'].tolist()
    
    print(f"ADAPTIVE EFFICIENCY (n={len(adaptive_efficiency)}):")
    print("[" + ", ".join(f"{x:.6f}" for x in adaptive_efficiency) + "]")
    
    print(f"\nSTATIC EFFICIENCY (n={len(static_efficiency)}):")
    print("[" + ", ".join(f"{x:.6f}" for x in static_efficiency) + "]")
    
    # Summary statistics
    print(f"\nSUMMARY STATISTICS:")
    print(f"Adaptive: Mean = {pd.Series(adaptive_efficiency).mean():.4f}, SD = {pd.Series(adaptive_efficiency).std():.4f}")
    print(f"Static:   Mean = {pd.Series(static_efficiency).mean():.4f}, SD = {pd.Series(static_efficiency).std():.4f}")
    print(f"Difference: {pd.Series(adaptive_efficiency).mean() - pd.Series(static_efficiency).mean():.4f}")
    
    # Save to files
    with open('h3_adaptive_efficiency.txt', 'w') as f:
        f.write("\n".join(f"{x:.6f}" for x in adaptive_efficiency))
    
    with open('h3_static_efficiency.txt', 'w') as f:
        f.write("\n".join(f"{x:.6f}" for x in static_efficiency))
    
    print(f"\n✅ Data saved to:")
    print(f"   h3_adaptive_efficiency.txt - {len(adaptive_efficiency)} values")
    print(f"   h3_static_efficiency.txt - {len(static_efficiency)} values")

if __name__ == "__main__":
    extract_efficiency_data()
