"""
Quantitative comparison between PDR codes and benchmark ensemble.
"""

import numpy as np
from typing import Dict, Optional

from .core import PDRModelOutput, ComparisonMetrics
from .ensemble import compute_ensemble_statistics


def compare_to_benchmark(
    code_output: PDRModelOutput,
    benchmark_ensemble: Dict[str, PDRModelOutput],
    quantity: str,
    av_grid: Optional[np.ndarray] = None,
    validation_thresholds: Optional[Dict[str, float]] = None
) -> ComparisonMetrics:
    """
    Compare code output against benchmark ensemble for specific quantity.

    Parameters
    ----------
    code_output : PDRModelOutput
        Code output to validate
    benchmark_ensemble : dict
        Benchmark codes for comparison
    quantity : str
        Quantity to compare (e.g., 'densities.H2')
    av_grid : np.ndarray, optional
        Common AV grid for comparison. If None, auto-generated.
    validation_thresholds : dict, optional
        Custom validation thresholds:
        - 'mean_deviation_pass': 0.2 (20%)
        - 'mean_deviation_warn': 0.5 (50%)
        - 'within_spread_pass': 0.8 (80%)

    Returns
    -------
    ComparisonMetrics
        Quantitative comparison metrics

    Examples
    --------
    >>> from pdr_benchmark import (load_benchmark_ensemble,
    ...                           load_benchmark_data,
    ...                           compare_to_benchmark)
    >>>
    >>> # Load data
    >>> ensemble = load_benchmark_ensemble('F1')
    >>> my_code = load_benchmark_data('F1', 'KOSMA')
    >>>
    >>> # Compare
    >>> metrics = compare_to_benchmark(my_code, ensemble, 'densities.H2')
    >>> print(f"Status: {metrics.validation_status}")
    >>> print(f"Mean deviation: {metrics.mean_deviation:.1%}")
    >>> print(f"Within spread: {metrics.within_spread:.1%}")
    """
    # Default validation thresholds
    if validation_thresholds is None:
        validation_thresholds = {
            'mean_deviation_pass': 0.2,   # 20%
            'mean_deviation_warn': 0.5,   # 50%
            'within_spread_pass': 0.8,    # 80%
        }

    # Auto-generate AV grid if not provided
    if av_grid is None:
        # Use logarithmic grid covering typical range
        av_grid = np.logspace(-4, 1.5, 200)

    # Compute ensemble statistics
    stats = compute_ensemble_statistics(benchmark_ensemble, quantity, av_grid)

    # Interpolate code output to same grid
    interp_output = code_output.interpolate_to_av(av_grid)
    code_values = interp_output.get_quantity(quantity)

    if code_values is None:
        raise ValueError(
            f"Code output does not have quantity '{quantity}'"
        )

    # Compute metrics
    # 1. Mean fractional deviation from median
    fractional_dev = np.abs((code_values - stats.median) / stats.median)
    mean_deviation = np.mean(fractional_dev)

    # 2. RMS error relative to median
    rms_error = np.sqrt(np.mean(((code_values - stats.median) / stats.median)**2))

    # 3. Fraction within 16-84 percentile spread
    within = (code_values >= stats.p16) & (code_values <= stats.p84)
    within_spread = within.sum() / len(within) * 100  # Convert to percentage

    # 4. Maximum deviation and where it occurs
    max_dev_idx = np.argmax(fractional_dev)
    max_deviation_av = av_grid[max_dev_idx]
    max_deviation_value = fractional_dev[max_dev_idx]

    # 5. Validation status
    if (mean_deviation < validation_thresholds['mean_deviation_pass'] and
        within_spread > validation_thresholds['within_spread_pass'] * 100):
        validation_status = 'PASS'
    elif mean_deviation < validation_thresholds['mean_deviation_warn']:
        validation_status = 'WARNING'
    else:
        validation_status = 'FAIL'

    return ComparisonMetrics(
        quantity_name=quantity,
        mean_deviation=mean_deviation,
        rms_error=rms_error,
        within_spread=within_spread,
        max_deviation_av=max_deviation_av,
        max_deviation_value=max_deviation_value,
        validation_status=validation_status
    )


def compare_multiple_quantities(
    code_output: PDRModelOutput,
    benchmark_ensemble: Dict[str, PDRModelOutput],
    quantities: list,
    av_grid: Optional[np.ndarray] = None
) -> Dict[str, ComparisonMetrics]:
    """
    Compare multiple quantities at once.

    Parameters
    ----------
    code_output : PDRModelOutput
        Code output to validate
    benchmark_ensemble : dict
        Benchmark codes for comparison
    quantities : list of str
        List of quantities to compare
    av_grid : np.ndarray, optional
        Common AV grid for comparison

    Returns
    -------
    dict
        Mapping of quantity names to ComparisonMetrics

    Examples
    --------
    >>> quantities = ['densities.H2', 'densities.CO', 'densities.C+']
    >>> all_metrics = compare_multiple_quantities(my_code, ensemble, quantities)
    >>> for qty, metrics in all_metrics.items():
    ...     print(f"{qty}: {metrics.validation_status}")
    """
    results = {}

    for quantity in quantities:
        try:
            metrics = compare_to_benchmark(
                code_output,
                benchmark_ensemble,
                quantity,
                av_grid
            )
            results[quantity] = metrics
        except Exception as e:
            print(f"Warning: Failed to compare {quantity}: {e}")
            continue

    return results


def generate_comparison_report(
    code_output: PDRModelOutput,
    benchmark_ensemble: Dict[str, PDRModelOutput],
    quantities: Optional[list] = None
) -> str:
    """
    Generate a text report of comparison results.

    Parameters
    ----------
    code_output : PDRModelOutput
        Code output to validate
    benchmark_ensemble : dict
        Benchmark codes for comparison
    quantities : list of str, optional
        Quantities to compare. If None, uses all available densities.

    Returns
    -------
    str
        Formatted text report

    Examples
    --------
    >>> report = generate_comparison_report(my_code, ensemble)
    >>> print(report)
    """
    if quantities is None:
        # Default: compare all densities
        quantities = [
            f'densities.{species}'
            for species in code_output.densities.keys()
        ]

    # Compare all quantities
    all_metrics = compare_multiple_quantities(
        code_output,
        benchmark_ensemble,
        quantities
    )

    # Generate report
    lines = []
    lines.append("=" * 70)
    lines.append(f"BENCHMARK COMPARISON REPORT: {code_output.model_name}")
    lines.append("=" * 70)
    lines.append("")

    # Summary statistics
    pass_count = sum(1 for m in all_metrics.values() if m.validation_status == 'PASS')
    warn_count = sum(1 for m in all_metrics.values() if m.validation_status == 'WARNING')
    fail_count = sum(1 for m in all_metrics.values() if m.validation_status == 'FAIL')

    lines.append(f"Total quantities compared: {len(all_metrics)}")
    lines.append(f"  PASS: {pass_count}")
    lines.append(f"  WARNING: {warn_count}")
    lines.append(f"  FAIL: {fail_count}")
    lines.append("")

    # Detailed results
    lines.append("Detailed Results:")
    lines.append("-" * 70)
    lines.append(f"{'Quantity':<30} {'Status':<10} {'Mean Dev':<12} {'In Spread':<10}")
    lines.append("-" * 70)

    for qty, metrics in sorted(all_metrics.items()):
        lines.append(
            f"{qty:<30} "
            f"{metrics.validation_status:<10} "
            f"{metrics.mean_deviation:>10.1%} "
            f"{metrics.within_spread:>9.1f}%"
        )

    lines.append("=" * 70)

    return "\n".join(lines)
