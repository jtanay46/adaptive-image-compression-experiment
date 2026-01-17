#!/usr/bin/env python3
"""
Extract data for H2: Pearson correlation
Quality vs RTT correlation in adaptive compression
"""

import pandas as pd

def extract_correlation_data():
    print("=== H2: CORRELATION DATA FOR PEARSON ANALYSIS ===")
    print("Null: No correlation | Alternative: Negative correlation between RTT and quality\n")
    
    # Load only adaptive data
    adaptive_df = pd.read_csv('cleaned_adaptive.csv')
    
    # Extract pairs for correlation
    rtt_values = adaptive_df['rtt'].tolist()
    quality_values = adaptive_df['quality'].tolist()
    
    print(f"RTT VALUES (n={len(rtt_values)}):")
    print("[" + ", ".join(f"{x:.6f}" for x in rtt_values) + "]")
    
    print(f"\nQUALITY VALUES (n={len(quality_values)}):")
    print("[" + ", ".join(f"{x}" for x in quality_values) + "]")
    
    # Show pairs for verification
    print(f"\nDATA PAIRS (RTT, Quality):")
    for i, (rtt, qual) in enumerate(zip(rtt_values, quality_values)):
        print(f"  {i+1:2d}. RTT: {rtt:.3f}s, Quality: {qual}")
    
    # Correlation calculation
    correlation = adaptive_df['rtt'].corr(adaptive_df['quality'])
    print(f"\nCORRELATION COEFFICIENT: {correlation:.4f}")
    
    # Save to files
    with open('h2_rtt_values.txt', 'w') as f:
        f.write("\n".join(f"{x:.6f}" for x in rtt_values))
    
    with open('h2_quality_values.txt', 'w') as f:
        f.write("\n".join(str(x) for x in quality_values))
    
    print(f"\n✅ Data saved to:")
    print(f"   h2_rtt_values.txt - {len(rtt_values)} values")
    print(f"   h2_quality_values.txt - {len(quality_values)} values")

if __name__ == "__main__":
    extract_correlation_data()
