#!/usr/bin/env python3
"""
Example 3: Multi-Model Comparison

This example demonstrates:
- Comparing results across different benchmark models
- Showing how radiation field and density affect chemistry
- Creating multi-panel comparison plots
"""

import numpy as np
import matplotlib.pyplot as plt
from pdr_benchmark import load_benchmark_data, get_model_parameters

# Models to compare
models = ['F1', 'F2', 'F3', 'F4']
code = 'KOSMA'  # Use KOSMA for all models

# Load data for all models
print(f"Loading {code} data for models {models}...")
data = {}
params = {}
for model in models:
    data[model] = load_benchmark_data(model, code)
    params[model] = get_model_parameters(model)
    print(f"  {model}: n={params[model]['density']:.2e} cm^-3, "
          f"χ={params[model]['chi']:.1e}")

# Create comparison plot
fig, axes = plt.subplots(2, 2, figsize=(14, 12))
fig.suptitle(f'{code} Benchmark Models: Effect of Density and Radiation Field',
             fontsize=16, fontweight='bold')

species_to_plot = [
    ('H2', 'H$_2$', axes[0, 0]),
    ('CO', 'CO', axes[0, 1]),
    ('C+', 'C$^+$', axes[1, 0]),
    ('C', 'C', axes[1, 1]),
]

colors = {'F1': 'blue', 'F2': 'red', 'F3': 'green', 'F4': 'orange'}
linestyles = {
    'F1': '-',   # low n, low χ
    'F2': '--',  # low n, high χ
    'F3': '-',   # high n, low χ
    'F4': '--',  # high n, high χ
}

for species, label, ax in species_to_plot:
    for model in models:
        if species not in data[model].densities:
            continue

        av = data[model].av
        density = data[model].densities[species]

        # Create label with parameters
        p = params[model]
        model_label = (f"{model}: n={p['density']:.1e}, "
                      f"χ={p['chi']:.0e}")

        ax.loglog(av, density,
                 color=colors[model],
                 linestyle=linestyles[model],
                 linewidth=2,
                 label=model_label,
                 alpha=0.8)

    ax.set_xlabel('A$_V$ [mag]', fontsize=12, fontweight='bold')
    ax.set_ylabel(f'n({label}) [cm$^{{-3}}$]', fontsize=12, fontweight='bold')
    ax.set_title(f'{label} Density', fontsize=13, fontweight='bold')
    ax.legend(fontsize=9, loc='best')
    ax.grid(True, alpha=0.3, which='both')

plt.tight_layout()
plt.savefig('example_03_multi_model.png', dpi=150)
print("\nSaved plot: example_03_multi_model.png")

# Analyze transition points
print("\n" + "="*70)
print("H-H2 Transition Analysis")
print("="*70)

for model in models:
    av = data[model].av
    h = data[model].densities['H']
    h2 = data[model].densities['H2']

    # Find where H = H2
    diff = np.abs(h - h2)
    idx = np.argmin(diff)
    av_transition = av[idx]

    print(f"{model}: H-H2 transition at AV ~ {av_transition:.3f} mag")
    print(f"      (n={params[model]['density']:.1e}, χ={params[model]['chi']:.0e})")

print("\n" + "="*70)
print("C+-C-CO Transition Analysis")
print("="*70)

for model in models:
    av = data[model].av
    cp = data[model].densities['C+']
    c = data[model].densities['C']
    co = data[model].densities['CO']

    # Find where CO = C+
    diff = np.abs(co - cp)
    valid = (co > 0) & (cp > 0)
    if valid.sum() > 0:
        idx = np.argmin(diff[valid])
        av_transition = av[valid][idx]
        print(f"{model}: CO ~ C+ at AV ~ {av_transition:.3f} mag")

print("\n" + "="*70)
print("Physical Interpretation")
print("="*70)
print("Low χ (F1, F3): H-H2 transition at lower AV, gradual chemistry")
print("High χ (F2, F4): H-H2 transition deeper, more UV penetration")
print("High n (F3, F4): Faster H2 formation, sharper transitions")
print("="*70)
