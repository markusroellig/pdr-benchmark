"""
Ensemble statistics across multiple PDR codes.

Functions for computing median, percentiles, and spread across
an ensemble of PDR model outputs.
"""

import numpy as np
from typing import Dict

from .core import PDRModelOutput, EnsembleStats


def compute_ensemble_statistics(
    ensemble: Dict[str, PDRModelOutput],
    quantity: str,
    av_grid: np.ndarray
) -> EnsembleStats:
    """
    Compute median and percentiles across codes for a specific quantity.

    Parameters
    ----------
    ensemble : dict
        Dictionary mapping code names to PDRModelOutput objects
    quantity : str
        Quantity to analyze in dot notation, e.g.:
        'densities.H2', 'heating_rates.photoelectric', 'gas_temperature'
    av_grid : np.ndarray
        Common AV grid for interpolation [mag]

    Returns
    -------
    EnsembleStats
        Statistical summary with median, 16th/84th percentiles

    Examples
    --------
    >>> from pdr_benchmark import load_benchmark_ensemble, compute_ensemble_statistics
    >>> import numpy as np
    >>>
    >>> # Load ensemble
    >>> ensemble = load_benchmark_ensemble('F1')
    >>>
    >>> # Define common grid
    >>> av_grid = np.logspace(-4, 1.5, 200)
    >>>
    >>> # Compute statistics
    >>> stats = compute_ensemble_statistics(ensemble, 'densities.H2', av_grid)
    >>> print(f"Median H2 density at AV=1: {stats.median[100]:.2e}")
    """
    # Collect interpolated values from all codes
    values_at_grid = []

    for code_name, output in ensemble.items():
        # Check if this code has the requested quantity
        if not output.has_quantity(quantity):
            continue

        # Interpolate to common grid
        try:
            interp_output = output.interpolate_to_av(av_grid)
            quantity_values = interp_output.get_quantity(quantity)

            if quantity_values is not None and len(quantity_values) == len(av_grid):
                values_at_grid.append(quantity_values)
        except Exception as e:
            print(f"Warning: Failed to interpolate {code_name}: {e}")
            continue

    if len(values_at_grid) == 0:
        raise ValueError(
            f"No codes in ensemble have quantity '{quantity}'. "
            f"Available codes: {list(ensemble.keys())}"
        )

    # Convert to 2D array (n_codes × n_points)
    values_array = np.array(values_at_grid)

    # Compute statistics along code axis (axis=0)
    median = np.median(values_array, axis=0)
    p16 = np.percentile(values_array, 16, axis=0)
    p84 = np.percentile(values_array, 84, axis=0)

    return EnsembleStats(
        av=av_grid.copy(),
        median=median,
        p16=p16,
        p84=p84,
        n_codes=len(values_at_grid),
        quantity_name=quantity
    )


def get_ensemble_spread(stats: EnsembleStats) -> np.ndarray:
    """
    Compute fractional spread of ensemble.

    Parameters
    ----------
    stats : EnsembleStats
        Ensemble statistics

    Returns
    -------
    np.ndarray
        Fractional spread (p84 - p16) / median

    Examples
    --------
    >>> spread = get_ensemble_spread(stats)
    >>> print(f"Mean spread: {spread.mean():.1%}")
    """
    spread = (stats.p84 - stats.p16) / stats.median
    return spread


def code_within_ensemble(
    code_output: PDRModelOutput,
    stats: EnsembleStats
) -> float:
    """
    Compute fraction of points where code is within ensemble spread.

    Parameters
    ----------
    code_output : PDRModelOutput
        Code output to check
    stats : EnsembleStats
        Ensemble statistics to compare against

    Returns
    -------
    float
        Fraction of points within 16-84 percentile range [0-1]

    Examples
    --------
    >>> from pdr_benchmark import load_benchmark_data
    >>> kosma = load_benchmark_data('F1', 'KOSMA')
    >>> fraction = code_within_ensemble(kosma, stats)
    >>> print(f"KOSMA within ensemble: {fraction:.1%}")
    """
    # Interpolate code to same grid as ensemble stats
    interp_output = code_output.interpolate_to_av(stats.av)
    code_values = interp_output.get_quantity(stats.quantity_name)

    if code_values is None:
        raise ValueError(
            f"Code '{code_output.model_name}' does not have "
            f"quantity '{stats.quantity_name}'"
        )

    # Check which points are within spread
    within = (code_values >= stats.p16) & (code_values <= stats.p84)

    return within.sum() / len(within)
