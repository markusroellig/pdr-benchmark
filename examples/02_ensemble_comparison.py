#!/usr/bin/env python3
"""
Example 2: Ensemble Comparison

This example demonstrates:
- Loading an ensemble of codes for a model
- Computing ensemble statistics (median, spread)
- Comparing a specific code against the ensemble
- Visualization with ensemble spread
"""

import numpy as np
import matplotlib.pyplot as plt
from pdr_benchmark import (
    load_benchmark_ensemble,
    load_benchmark_data,
    compute_ensemble_statistics,
    compare_to_benchmark
)

# Load ensemble for model F1
print("Loading ensemble for model F1...")
ensemble_f1 = load_benchmark_ensemble('F1')
print(f"Loaded {len(ensemble_f1)} codes")

# Define common AV grid for comparison
av_grid = np.logspace(-4, 1.5, 200)  # 10^-4 to 10^1.5 mag

# Compute ensemble statistics for H2 density
print("\nComputing ensemble statistics for H2 density...")
h2_stats = compute_ensemble_statistics(ensemble_f1, 'densities.H2', av_grid)
print(f"  Used {h2_stats.n_codes} codes")
print(f"  Median H2 at AV=1 mag: {h2_stats.median[100]:.2e} cm^-3")

# Compute statistics for CO density
print("\nComputing ensemble statistics for CO density...")
co_stats = compute_ensemble_statistics(ensemble_f1, 'densities.CO', av_grid)

# Load KOSMA for comparison
kosma_f1 = load_benchmark_data('F1', 'KOSMA')

# Compare KOSMA against ensemble
print("\nComparing KOSMA against ensemble:")
h2_metrics = compare_to_benchmark(kosma_f1, ensemble_f1, 'densities.H2', av_grid)
print(f"  H2 - Mean deviation: {h2_metrics.mean_deviation:.1%}")
print(f"  H2 - Within spread: {h2_metrics.within_spread:.1f}%")
print(f"  H2 - Validation status: {h2_metrics.validation_status}")

co_metrics = compare_to_benchmark(kosma_f1, ensemble_f1, 'densities.CO', av_grid)
print(f"  CO - Mean deviation: {co_metrics.mean_deviation:.1%}")
print(f"  CO - Within spread: {co_metrics.within_spread:.1f}%")
print(f"  CO - Validation status: {co_metrics.validation_status}")

# Create visualization
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 10))

# Plot H2 with ensemble spread
ax1.fill_between(h2_stats.av, h2_stats.p16, h2_stats.p84,
                 color='lightblue', alpha=0.5, label='Ensemble 16-84%ile')
ax1.loglog(h2_stats.av, h2_stats.median, 'k--', linewidth=2,
           label=f'Ensemble median ({h2_stats.n_codes} codes)')

# Add KOSMA
kosma_interp = kosma_f1.interpolate_to_av(av_grid)
ax1.loglog(av_grid, kosma_interp.densities['H2'], 'b-', linewidth=2.5,
           label='KOSMA', alpha=0.8)

ax1.set_xlabel('A$_V$ [mag]', fontsize=12)
ax1.set_ylabel('n(H$_2$) [cm$^{-3}$]', fontsize=12)
ax1.set_title('Model F1: H$_2$ Density - KOSMA vs Benchmark Ensemble',
              fontsize=14, fontweight='bold')
ax1.legend(fontsize=10)
ax1.grid(True, alpha=0.3, which='both')

# Add metrics text box
textstr = f'KOSMA Validation:\n'
textstr += f'Mean deviation: {h2_metrics.mean_deviation:.1%}\n'
textstr += f'Within spread: {h2_metrics.within_spread:.1f}%\n'
textstr += f'Status: {h2_metrics.validation_status}'
props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
ax1.text(0.02, 0.97, textstr, transform=ax1.transAxes, fontsize=10,
         verticalalignment='top', bbox=props)

# Plot CO with ensemble spread
ax2.fill_between(co_stats.av, co_stats.p16, co_stats.p84,
                 color='lightcoral', alpha=0.5, label='Ensemble 16-84%ile')
ax2.loglog(co_stats.av, co_stats.median, 'k--', linewidth=2,
           label=f'Ensemble median ({co_stats.n_codes} codes)')

# Add KOSMA
ax2.loglog(av_grid, kosma_interp.densities['CO'], 'r-', linewidth=2.5,
           label='KOSMA', alpha=0.8)

ax2.set_xlabel('A$_V$ [mag]', fontsize=12)
ax2.set_ylabel('n(CO) [cm$^{-3}$]', fontsize=12)
ax2.set_title('Model F1: CO Density - KOSMA vs Benchmark Ensemble',
              fontsize=14, fontweight='bold')
ax2.legend(fontsize=10)
ax2.grid(True, alpha=0.3, which='both')

# Add metrics text box
textstr = f'KOSMA Validation:\n'
textstr += f'Mean deviation: {co_metrics.mean_deviation:.1%}\n'
textstr += f'Within spread: {co_metrics.within_spread:.1f}%\n'
textstr += f'Status: {co_metrics.validation_status}'
ax2.text(0.02, 0.97, textstr, transform=ax2.transAxes, fontsize=10,
         verticalalignment='top', bbox=props)

plt.tight_layout()
plt.savefig('example_02_ensemble_comparison.png', dpi=150)
print("\nSaved plot: example_02_ensemble_comparison.png")

# Print ensemble spread statistics
print("\nEnsemble spread (fractional):")
h2_spread = (h2_stats.p84 - h2_stats.p16) / h2_stats.median
print(f"  H2 - Mean: {h2_spread.mean():.1%}, Max: {h2_spread.max():.1%}")
co_spread = (co_stats.p84 - co_stats.p16) / co_stats.median
print(f"  CO - Mean: {co_spread.mean():.1%}, Max: {co_spread.max():.1%}")
