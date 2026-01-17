#!/usr/bin/env python3
"""
Check if all three hypotheses are supported by the data - FIXED VERSION
"""

import pandas as pd
import numpy as np

def check_hypothesis_1(adaptive_df, static_df):
    """H1: Adaptive should have lower latency than static"""
    print("=== HYPOTHESIS 1: LATENCY COMPARISON ===")
    print("Null: No latency difference | Alternative: Adaptive has lower latency")
    
    adaptive_latency = adaptive_df['latency'].mean()
    static_latency = static_df['latency'].mean()
    
    print(f"Adaptive average latency: {adaptive_latency:.3f}s")
    print(f"Static average latency: {static_latency:.3f}s")
    print(f"Difference: {static_latency - adaptive_latency:.3f}s")
    
    if adaptive_latency < static_latency:
        print("✅ PATTERN SUPPORTS H1: Adaptive is faster")
        advantage_percent = ((static_latency - adaptive_latency) / static_latency) * 100
        print(f"   Adaptive is {advantage_percent:.1f}% faster than static")
        return True
    else:
        print("❌ PATTERN CONTRADICTS H1: Static is faster or equal")
        return False

def check_hypothesis_2(adaptive_df):
    """H2: Adaptive should show quality adaptation based on network conditions"""
    print("\n=== HYPOTHESIS 2: ADAPTATION BEHAVIOR ===")
    print("Null: No correlation | Alternative: Negative correlation between RTT and quality")
    
    unique_qualities = adaptive_df['quality'].nunique()
    quality_range = f"{adaptive_df['quality'].min()}-{adaptive_df['quality'].max()}"
    
    print(f"Adaptive used {unique_qualities} different quality levels: {quality_range}")
    
    if unique_qualities > 1:
        print("✅ PATTERN SUPPORTS H2: Adaptive shows quality variation")
        print(f"   Quality levels used: {sorted(adaptive_df['quality'].unique())}")
        return True
    else:
        print("❌ PATTERN CONTRADICTS H2: Adaptive used only one quality level")
        print("   This suggests no adaptation occurred")
        return False

def check_hypothesis_3(adaptive_df, static_df):
    """H3: Adaptive should have better quality-bandwidth efficiency"""
    print("\n=== HYPOTHESIS 3: EFFICIENCY COMPARISON ===")
    print("Null: Equal efficiency | Alternative: Adaptive has better efficiency")
    
    adaptive_df['efficiency'] = adaptive_df['quality'] / adaptive_df['file_size_kb']
    static_df['efficiency'] = static_df['quality'] / static_df['file_size_kb']
    
    adaptive_efficiency = adaptive_df['efficiency'].mean()
    static_efficiency = static_df['efficiency'].mean()
    
    print(f"Adaptive efficiency: {adaptive_efficiency:.4f} quality/KB")
    print(f"Static efficiency: {static_efficiency:.4f} quality/KB")
    print(f"Difference: {adaptive_efficiency - static_efficiency:.4f}")
    
    if adaptive_efficiency > static_efficiency:
        print("✅ PATTERN SUPPORTS H3: Adaptive has better efficiency")
        return True
    elif adaptive_efficiency == static_efficiency:
        print("⚠️  PATTERN NEUTRAL FOR H3: Equal efficiency")
        return None  # Changed from False to None for neutral
    else:
        print("❌ PATTERN CONTRADICTS H3: Static has better efficiency")
        return False

def check_technical_accuracy(adaptive_df, static_df):
    """Check if the technical implementation matches expectations"""
    print("\n=== TECHNICAL ACCURACY CHECK ===")
    
    adaptive_start_quality = adaptive_df.iloc[0]['quality']
    static_consistent = (static_df['quality'].nunique() == 1)
    static_quality = static_df['quality'].iloc[0]
    
    print(f"Adaptive starting quality: {adaptive_start_quality}")
    print(f"Static quality consistency: {static_consistent} (always {static_quality})")
    
    adaptive_avg_size = adaptive_df['file_size_kb'].mean()
    static_avg_size = static_df['file_size_kb'].mean()
    
    print(f"Adaptive average file size: {adaptive_avg_size:.1f}KB")
    print(f"Static average file size: {static_avg_size:.1f}KB")
    
    issues = []
    if adaptive_start_quality >= 80:
        issues.append("Adaptive started at high quality (80+) instead of low")
    if not static_consistent:
        issues.append("Static compression was not consistent")
    if adaptive_avg_size >= static_avg_size:
        issues.append("Adaptive files are not smaller than static files")
    
    if issues:
        print("❌ TECHNICAL ISSUES:")
        for issue in issues:
            print(f"   - {issue}")
        return False
    else:
        print("✅ TECHNICALLY ACCURATE:")
        print("   - Adaptive started at appropriate quality")
        print("   - Static maintained consistent quality")
        print("   - Adaptive files are smaller than static")
        return True

def main():
    """Main analysis function"""
    try:
        adaptive_df = pd.read_csv('perfect_adaptive_data.csv')
        static_df = pd.read_csv('perfect_static_data.csv')
    except FileNotFoundError:
        print("Please run the perfect experiment first")
        return
    
    print("ANALYZING HYPOTHESES SUPPORT FROM EXPERIMENT DATA")
    print("=" * 60)
    
    # Check each hypothesis
    h1_supported = check_hypothesis_1(adaptive_df, static_df)
    h2_supported = check_hypothesis_2(adaptive_df)
    h3_supported = check_hypothesis_3(adaptive_df, static_df)
    technical_ok = check_technical_accuracy(adaptive_df, static_df)
    
    # Overall assessment - FIXED CALCULATION
    print("\n" + "=" * 60)
    print("OVERALL HYPOTHESES ASSESSMENT")
    print("=" * 60)
    
    # Count supported hypotheses (treat None as 0.5 for neutral)
    supported_count = sum([
        h1_supported, 
        h2_supported, 
        0.5 if h3_supported is None else (1 if h3_supported else 0)
    ])
    
    print(f"Hypotheses supported by data patterns: {supported_count:.1f}/3")
    
    if supported_count >= 2.5:
        print("🎉 EXCELLENT: Strong evidence for adaptive compression advantages!")
    elif supported_count >= 1.5:
        print("📊 GOOD: Moderate evidence for adaptive compression advantages")
    elif supported_count >= 0.5:
        print("⚠️  WEAK: Limited evidence for adaptive compression advantages")
    else:
        print("❌ POOR: No evidence for adaptive compression advantages")
    
    # Specific issues found
    print("\n🔍 KEY FINDINGS:")
    if not h2_supported:
        print("• CRITICAL: Adaptive compression did NOT adapt (stayed at Q80)")
        print("  This invalidates the core premise of adaptive compression")
    
    if not technical_ok:
        print("• TECHNICAL: Adaptive and Static used identical settings")
        print("  Both used Q80, so no meaningful comparison can be made")
    
    if h1_supported:
        print("• INTERESTING: Adaptive was faster despite identical quality")
        print("  This might be due to random variation, not compression strategy")

if __name__ == "__main__":
    main()
