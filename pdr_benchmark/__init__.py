"""
pdr-benchmark: Tools for PDR Benchmark Data Analysis

A comprehensive Python package for working with Photon-Dominated Region (PDR)
benchmark data from Röllig et al. (2007).

Main Components
---------------
- PDRModelOutput : Standard data structure for PDR model outputs
- load_benchmark_data : Load benchmark data for specific model/code
- load_benchmark_ensemble : Load all codes for ensemble analysis
- compute_ensemble_statistics : Calculate median and spread across codes
- compare_to_benchmark : Quantitative comparison against benchmark
- plot_comparison : Visualization tools

Examples
--------
>>> from pdr_benchmark import (load_benchmark_data,
...                           load_benchmark_ensemble,
...                           compare_to_benchmark)
>>>
>>> # Load specific code
>>> kosma_f1 = load_benchmark_data('F1', 'KOSMA')
>>>
>>> # Load ensemble
>>> ensemble_f1 = load_benchmark_ensemble('F1')
>>>
>>> # Compare
>>> metrics = compare_to_benchmark(kosma_f1, ensemble_f1, 'densities.H2')
>>> print(metrics.validation_status)
"""

__version__ = "0.1.0"
__author__ = "PDR Benchmark Community"
__license__ = "MIT"

# Core data structures
from .core import (
    PDRModelOutput,
    EnsembleStats,
    ComparisonMetrics
)

# Data loading
from .data import (
    load_benchmark_data,
    load_benchmark_ensemble,
    list_available_models,
    list_available_codes,
    get_model_parameters,
    get_data_directory
)

# Ensemble statistics
from .ensemble import (
    compute_ensemble_statistics,
    get_ensemble_spread,
    code_within_ensemble
)

# Comparison tools
from .comparison import (
    compare_to_benchmark,
    compare_multiple_quantities,
    generate_comparison_report
)

# Public API
__all__ = [
    # Version
    '__version__',

    # Core classes
    'PDRModelOutput',
    'EnsembleStats',
    'ComparisonMetrics',

    # Data loading
    'load_benchmark_data',
    'load_benchmark_ensemble',
    'list_available_models',
    'list_available_codes',
    'get_model_parameters',
    'get_data_directory',

    # Ensemble statistics
    'compute_ensemble_statistics',
    'get_ensemble_spread',
    'code_within_ensemble',

    # Comparison
    'compare_to_benchmark',
    'compare_multiple_quantities',
    'generate_comparison_report',
]
