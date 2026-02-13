#!/usr/bin/env python3
"""
Example 1: Basic Usage of pdr-benchmark

This example demonstrates:
- Loading benchmark data for a specific model and code
- Accessing different quantities
- Basic plotting
"""

import numpy as np
import matplotlib.pyplot as plt
from pdr_benchmark import load_benchmark_data, list_available_codes

# List available codes for model F1
print("Available codes for model F1:")
codes = list_available_codes('F1')
for code in codes:
    print(f"  - {code}")

# Load KOSMA data for model F1
print("\nLoading KOSMA data for model F1...")
kosma_f1 = load_benchmark_data('F1', 'KOSMA')

# Print basic information
print(f"\nModel: {kosma_f1.model_name}")
print(f"Number of spatial points: {kosma_f1.n_points}")
print(f"AV range: {kosma_f1.av.min():.2e} to {kosma_f1.av.max():.2e} mag")
print(f"Available species: {kosma_f1.available_species}")

# Access specific quantities
print("\nAccessing quantities:")
print(f"  H2 density shape: {kosma_f1.densities['H2'].shape}")
print(f"  CO density shape: {kosma_f1.densities['CO'].shape}")
print(f"  Has gas temperature: {kosma_f1.gas_temperature is not None}")
print(f"  Has surface brightness: {len(kosma_f1.surface_brightness) > 0}")

# Use generic accessor
h2_density = kosma_f1.get_quantity('densities.H2')
print(f"\nH2 density at AV=1 mag:")
idx = np.argmin(np.abs(kosma_f1.av - 1.0))
print(f"  n(H2) = {h2_density[idx]:.2e} cm^-3")

# Simple plot
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

# Plot H2 and CO densities
ax1.loglog(kosma_f1.av, kosma_f1.densities['H2'], 'b-', label='H₂', linewidth=2)
ax1.loglog(kosma_f1.av, kosma_f1.densities['CO'], 'r-', label='CO', linewidth=2)
ax1.set_xlabel('A$_V$ [mag]', fontsize=12)
ax1.set_ylabel('Density [cm⁻³]', fontsize=12)
ax1.set_title('KOSMA Model F1: Molecular Densities', fontsize=14, fontweight='bold')
ax1.legend(fontsize=11)
ax1.grid(True, alpha=0.3)

# Plot carbon species
ax2.loglog(kosma_f1.av, kosma_f1.densities['C+'], 'g--', label='C⁺', linewidth=2)
ax2.loglog(kosma_f1.av, kosma_f1.densities['C'], 'm--', label='C', linewidth=2)
ax2.loglog(kosma_f1.av, kosma_f1.densities['CO'], 'r-', label='CO', linewidth=2)
ax2.set_xlabel('A$_V$ [mag]', fontsize=12)
ax2.set_ylabel('Density [cm⁻³]', fontsize=12)
ax2.set_title('KOSMA Model F1: Carbon Chemistry', fontsize=14, fontweight='bold')
ax2.legend(fontsize=11)
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('example_01_basic_usage.png', dpi=150)
print("\nSaved plot: example_01_basic_usage.png")

# Show surface brightness values
print("\nSurface brightness:")
for line, value in kosma_f1.surface_brightness.items():
    print(f"  {line:15s}: {value:.3e} erg/s/cm²/sr")
