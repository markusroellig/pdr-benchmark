#!/usr/bin/env python3
"""
Example 4: Chemistry Code Comparison for Variable Temperature Model

This example demonstrates:
- Comparing chemistry predictions across different PDR codes
- Using a variable temperature model (V2) with high radiation field
- Analyzing code-to-code differences in chemical transitions
- Visualizing temperature-dependent chemistry variations
"""

import numpy as np
import matplotlib.pyplot as plt
from pdr_benchmark import (
    load_benchmark_ensemble,
    list_available_codes,
    get_model_parameters,
    compute_ensemble_statistics
)

# Use V2: variable temperature, n=3.16e2 cm^-3, χ=1e5 (high radiation)
model = 'V2'

print(f"Loading ensemble for model {model}...")
ensemble = load_benchmark_ensemble(model)
print(f"Loaded {len(ensemble)} codes: {list(ensemble.keys())}")

# Get model parameters
params = get_model_parameters(model)
print(f"\nModel parameters:")
print(f"  Density: {params['density']:.2e} cm^-3")
print(f"  Radiation field: χ = {params['chi']:.0e} (Draine units)")
print(f"  Temperature: {'Variable (calculated)' if params.get('calculate_T') else 'Fixed'}")

# Select representative codes for detailed comparison
# Available for V2: Bensch, CLOUDY, COSTAR, HTBKW, KOSMA, Leiden, Meijerink, Meudon, Sternberg, UCL_PDR
codes_to_compare = ['KOSMA', 'Meudon', 'CLOUDY', 'UCL_PDR', 'Leiden', 'Sternberg','Bensch']
# Filter to only available codes
codes_to_compare = [c for c in codes_to_compare if c in ensemble]
print(f"\nComparing {len(codes_to_compare)} codes: {codes_to_compare}")

# Define common AV grid
av_grid = np.logspace(-4, 1.5, 200)

# Compute ensemble statistics for key species
print("\nComputing ensemble statistics...")
h2_stats = compute_ensemble_statistics(ensemble, 'densities.H2', av_grid)
co_stats = compute_ensemble_statistics(ensemble, 'densities.CO', av_grid)
cp_stats = compute_ensemble_statistics(ensemble, 'densities.C+', av_grid)
c_stats = compute_ensemble_statistics(ensemble, 'densities.C', av_grid)

# Also get temperature statistics
temp_stats = compute_ensemble_statistics(ensemble, 'gas_temperature', av_grid)

# Create comprehensive comparison plot
fig = plt.figure(figsize=(16, 12))
gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)

# Main title
fig.suptitle(f'Model {model} Chemistry: Code Comparison\n'
             f'n={params["density"]:.1e} cm$^{{-3}}$, χ={params["chi"]:.0e} (Variable T)',
             fontsize=16, fontweight='bold')

# Define colors for codes
colors = {
    'KOSMA': 'blue',
    'Meudon': 'red',
    'CLOUDY': 'green',
    'UCL_PDR': 'purple',
    'Leiden': 'orange',
    'Sternberg': 'brown',
    'Bensch': 'pink',
    'HTBKW': 'gray',
    'COSTAR': 'cyan',
    'Meijerink': 'magenta'
}

# Plot 1: Temperature comparison (top left, spans 2 columns)
ax_temp = fig.add_subplot(gs[0, :2])
for code in codes_to_compare:
    if code not in ensemble:
        continue
    code_data = ensemble[code]
    if code_data.gas_temperature is not None:
        interp_data = code_data.interpolate_to_av(av_grid)
        ax_temp.semilogx(av_grid, interp_data.gas_temperature,
                        color=colors.get(code, 'black'),
                        linewidth=2, label=code, alpha=0.8)

# Add ensemble median
if temp_stats.median is not None:
    ax_temp.semilogx(av_grid, temp_stats.median, 'k--',
                    linewidth=2.5, label=f'Ensemble median ({temp_stats.n_codes} codes)',
                    alpha=0.7)

ax_temp.set_xlabel('A$_V$ [mag]', fontsize=12, fontweight='bold')
ax_temp.set_ylabel('T$_{gas}$ [K]', fontsize=12, fontweight='bold')
ax_temp.set_title('Gas Temperature', fontsize=13, fontweight='bold')
ax_temp.legend(fontsize=9, loc='best')
ax_temp.grid(True, alpha=0.3)
ax_temp.set_xlim(av_grid.min(), av_grid.max())

# Plot 2: H2 density (middle row, left)
ax_h2 = fig.add_subplot(gs[1, 0])
for code in codes_to_compare:
    if code not in ensemble or 'H2' not in ensemble[code].densities:
        continue
    code_data = ensemble[code]
    interp_data = code_data.interpolate_to_av(av_grid)
    ax_h2.loglog(av_grid, interp_data.densities['H2'],
                color=colors.get(code, 'black'),
                linewidth=2, label=code, alpha=0.8)

# Add ensemble spread
ax_h2.fill_between(h2_stats.av, h2_stats.p16, h2_stats.p84,
                   color='lightblue', alpha=0.3, label='16-84%ile spread')

ax_h2.set_xlabel('A$_V$ [mag]', fontsize=11, fontweight='bold')
ax_h2.set_ylabel('n(H$_2$) [cm$^{-3}$]', fontsize=11, fontweight='bold')
ax_h2.set_title('H$_2$ Density', fontsize=12, fontweight='bold')
ax_h2.grid(True, alpha=0.3, which='both')
ax_h2.set_xlim(av_grid.min(), av_grid.max())

# Plot 3: CO density (middle row, center)
ax_co = fig.add_subplot(gs[1, 1])
for code in codes_to_compare:
    if code not in ensemble or 'CO' not in ensemble[code].densities:
        continue
    code_data = ensemble[code]
    interp_data = code_data.interpolate_to_av(av_grid)
    ax_co.loglog(av_grid, interp_data.densities['CO'],
                color=colors.get(code, 'black'),
                linewidth=2, label=code, alpha=0.8)

# Add ensemble spread
ax_co.fill_between(co_stats.av, co_stats.p16, co_stats.p84,
                   color='lightcoral', alpha=0.3, label='16-84%ile spread')

ax_co.set_xlabel('A$_V$ [mag]', fontsize=11, fontweight='bold')
ax_co.set_ylabel('n(CO) [cm$^{-3}$]', fontsize=11, fontweight='bold')
ax_co.set_title('CO Density', fontsize=12, fontweight='bold')
ax_co.grid(True, alpha=0.3, which='both')
ax_co.set_xlim(av_grid.min(), av_grid.max())

# Plot 4: C+ density (middle row, right)
ax_cp = fig.add_subplot(gs[1, 2])
for code in codes_to_compare:
    if code not in ensemble or 'C+' not in ensemble[code].densities:
        continue
    code_data = ensemble[code]
    interp_data = code_data.interpolate_to_av(av_grid)
    ax_cp.loglog(av_grid, interp_data.densities['C+'],
                color=colors.get(code, 'black'),
                linewidth=2, label=code, alpha=0.8)

# Add ensemble spread
ax_cp.fill_between(cp_stats.av, cp_stats.p16, cp_stats.p84,
                   color='lightgreen', alpha=0.3, label='16-84%ile spread')

ax_cp.set_xlabel('A$_V$ [mag]', fontsize=11, fontweight='bold')
ax_cp.set_ylabel('n(C$^+$) [cm$^{-3}$]', fontsize=11, fontweight='bold')
ax_cp.set_title('C$^+$ Density', fontsize=12, fontweight='bold')
ax_cp.grid(True, alpha=0.3, which='both')
ax_cp.set_xlim(av_grid.min(), av_grid.max())

# Plot 5: C density (bottom row, left)
ax_c = fig.add_subplot(gs[2, 0])
for code in codes_to_compare:
    if code not in ensemble or 'C' not in ensemble[code].densities:
        continue
    code_data = ensemble[code]
    interp_data = code_data.interpolate_to_av(av_grid)
    ax_c.loglog(av_grid, interp_data.densities['C'],
               color=colors.get(code, 'black'),
               linewidth=2, label=code, alpha=0.8)

# Add ensemble spread
ax_c.fill_between(c_stats.av, c_stats.p16, c_stats.p84,
                  color='lightyellow', alpha=0.5, label='16-84%ile spread')

ax_c.set_xlabel('A$_V$ [mag]', fontsize=11, fontweight='bold')
ax_c.set_ylabel('n(C) [cm$^{-3}$]', fontsize=11, fontweight='bold')
ax_c.set_title('C Density', fontsize=12, fontweight='bold')
ax_c.grid(True, alpha=0.3, which='both')
ax_c.set_xlim(av_grid.min(), av_grid.max())

# Plot 6: Carbon chemistry transitions (bottom row, center & right combined)
ax_carbon = fig.add_subplot(gs[2, 1:])
for code in codes_to_compare:
    if code not in ensemble:
        continue
    code_data = ensemble[code]

    # Check if all carbon species are available
    if all(sp in code_data.densities for sp in ['C+', 'C', 'CO']):
        interp_data = code_data.interpolate_to_av(av_grid)

        # Plot C+/C/CO fractions
        c_total = (interp_data.densities['C+'] +
                   interp_data.densities['C'] +
                   interp_data.densities['CO'])

        co_frac = interp_data.densities['CO'] / c_total

        ax_carbon.semilogx(av_grid, co_frac,
                          color=colors.get(code, 'black'),
                          linewidth=2.5, label=code, alpha=0.8)

ax_carbon.axhline(y=0.5, color='gray', linestyle=':', linewidth=1.5,
                 alpha=0.7, label='50% CO fraction')
ax_carbon.set_xlabel('A$_V$ [mag]', fontsize=11, fontweight='bold')
ax_carbon.set_ylabel('CO Fraction [CO/(C$^+$+C+CO)]', fontsize=11, fontweight='bold')
ax_carbon.set_title('Carbon Chemistry: CO Formation', fontsize=12, fontweight='bold')
ax_carbon.legend(fontsize=9, loc='best')
ax_carbon.grid(True, alpha=0.3)
ax_carbon.set_xlim(av_grid.min(), av_grid.max())
ax_carbon.set_ylim(-0.05, 1.05)

# Statistics box (top right)
ax_stats = fig.add_subplot(gs[0, 2])
ax_stats.axis('off')

# Calculate ensemble spreads (use nanmean/nanmax to handle NaN values)
h2_spread = (h2_stats.p84 - h2_stats.p16) / h2_stats.median
co_spread = (co_stats.p84 - co_stats.p16) / co_stats.median

stats_text = f"Ensemble Statistics\n"
stats_text += f"{'='*35}\n\n"
stats_text += f"Number of codes: {len(ensemble)}\n"
stats_text += f"Comparing: {len(codes_to_compare)}\n\n"
stats_text += f"Mean Ensemble Spread:\n"
stats_text += f"  H₂:  {np.nanmean(h2_spread):.1%}\n"
stats_text += f"  CO:  {np.nanmean(co_spread):.1%}\n\n"
stats_text += f"Max Ensemble Spread:\n"
stats_text += f"  H₂:  {np.nanmax(h2_spread):.1%}\n"
stats_text += f"  CO:  {np.nanmax(co_spread):.1%}\n\n"

# Find CO transition AV for different codes
stats_text += f"CO Transition (50% frac):\n"
for code in codes_to_compare[:3]:  # Just show first 3
    if code in ensemble:
        code_data = ensemble[code]
        if all(sp in code_data.densities for sp in ['C+', 'C', 'CO']):
            interp_data = code_data.interpolate_to_av(av_grid)
            c_total = (interp_data.densities['C+'] +
                      interp_data.densities['C'] +
                      interp_data.densities['CO'])
            co_frac = interp_data.densities['CO'] / c_total

            # Find where CO fraction crosses 50%
            idx = np.argmin(np.abs(co_frac - 0.5))
            stats_text += f"  {code}: A_V ~ {av_grid[idx]:.2f}\n"

ax_stats.text(0.1, 0.95, stats_text, transform=ax_stats.transAxes,
             fontsize=10, verticalalignment='top', family='monospace',
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

plt.savefig('example_04_chemistry_code_comparison.png', dpi=150, bbox_inches='tight')
print("\nSaved plot: example_04_chemistry_code_comparison.png")

# Detailed analysis
print("\n" + "="*80)
print("Code-to-Code Chemistry Comparison Analysis")
print("="*80)

print(f"\nModel {model}: Variable temperature, n={params['density']:.1e} cm^-3, "
      f"χ={params['chi']:.0e}")

# Analyze H2 formation
print("\n" + "-"*80)
print("H2 Formation: Density at AV=1 mag")
print("-"*80)
for code in sorted(codes_to_compare):
    if code in ensemble and 'H2' in ensemble[code].densities:
        interp_data = ensemble[code].interpolate_to_av(av_grid)
        idx = np.argmin(np.abs(av_grid - 1.0))
        h2_dens = interp_data.densities['H2'][idx]
        print(f"{code:12s}: n(H2) = {h2_dens:.3e} cm^-3")

# Analyze CO formation
print("\n" + "-"*80)
print("CO Formation: Transition depths (AV where CO reaches 50% of carbon)")
print("-"*80)
for code in sorted(codes_to_compare):
    if code in ensemble:
        code_data = ensemble[code]
        if all(sp in code_data.densities for sp in ['C+', 'C', 'CO']):
            interp_data = code_data.interpolate_to_av(av_grid)
            c_total = (interp_data.densities['C+'] +
                      interp_data.densities['C'] +
                      interp_data.densities['CO'])
            co_frac = interp_data.densities['CO'] / c_total

            idx = np.argmin(np.abs(co_frac - 0.5))
            av_co_trans = av_grid[idx]
            print(f"{code:12s}: A_V ~ {av_co_trans:.3f} mag")

# Temperature analysis
print("\n" + "-"*80)
print("Temperature Structure: T_gas at surface and at AV=1")
print("-"*80)
for code in sorted(codes_to_compare):
    if code in ensemble and ensemble[code].gas_temperature is not None:
        interp_data = ensemble[code].interpolate_to_av(av_grid)
        t_surf = interp_data.gas_temperature[0]
        idx = np.argmin(np.abs(av_grid - 1.0))
        t_av1 = interp_data.gas_temperature[idx]
        print(f"{code:12s}: T(AV=0) = {t_surf:.1f} K, T(AV=1) = {t_av1:.1f} K")

print("\n" + "="*80)
print("Key Findings:")
print("="*80)
print("1. Code predictions show variations in:")
print("   - Temperature structure (especially at cloud surface)")
print("   - Chemical transition depths (H/H2, C+/C/CO)")
print("   - Absolute abundances at same AV")
print("\n2. High radiation field (χ=1e5) causes:")
print("   - Elevated surface temperatures (>1000 K)")
print("   - Deeper penetration of ionizing radiation")
print("   - Later CO formation (at higher AV)")
print("\n3. Ensemble spread quantifies uncertainty from:")
print("   - Different chemical networks")
print("   - Different treatment of H2 formation")
print("   - Different heating/cooling balance")
print("="*80)
