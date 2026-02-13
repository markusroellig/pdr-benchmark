"""
Functions for loading PDR benchmark data.

Provides access to the complete Röllig et al. (2007) benchmark dataset
in standardized PDRModelOutput format.
"""

import json
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional

from .core import PDRModelOutput


def get_data_directory() -> Path:
    """
    Get path to benchmark_data directory.

    Returns
    -------
    Path
        Path to benchmark_data directory

    Raises
    ------
    FileNotFoundError
        If data directory not found
    """
    # Data is in benchmark_data/ relative to package root
    package_dir = Path(__file__).parent.parent
    data_dir = package_dir / "benchmark_data" / "json"

    if not data_dir.exists():
        raise FileNotFoundError(
            f"Benchmark data directory not found: {data_dir}\n"
            "Please ensure benchmark_data/json/ exists in the package."
        )

    return data_dir


def list_available_models() -> List[str]:
    """
    List all available benchmark models.

    Returns
    -------
    list of str
        Model names: ['F1', 'F2', 'F3', 'F4', 'V1', 'V2', 'V3', 'V4']

    Examples
    --------
    >>> models = list_available_models()
    >>> print(models)
    ['F1', 'F2', 'F3', 'F4', 'V1', 'V2', 'V3', 'V4']
    """
    data_dir = get_data_directory()
    models = sorted([d.name for d in data_dir.iterdir() if d.is_dir()])
    return models


def list_available_codes(model: str) -> List[str]:
    """
    List all codes that have data for a specific model.

    Parameters
    ----------
    model : str
        Model name (e.g., 'F1', 'V1')

    Returns
    -------
    list of str
        Code names that have data for this model

    Examples
    --------
    >>> codes = list_available_codes('F1')
    >>> print(codes)
    ['Bensch', 'CLOUDY', 'HTBKW', 'KOSMA', 'Leiden', 'Meudon', ...]
    """
    data_dir = get_data_directory()
    model_dir = data_dir / model

    if not model_dir.exists():
        raise ValueError(
            f"Model '{model}' not found. "
            f"Available models: {list_available_models()}"
        )

    codes = sorted([
        f.stem for f in model_dir.glob("*.json")
    ])
    return codes


def load_benchmark_data(model: str, code: str) -> PDRModelOutput:
    """
    Load benchmark data for a specific model and code.

    Parameters
    ----------
    model : str
        Model name: 'F1', 'F2', 'F3', 'F4', 'V1', 'V2', 'V3', 'V4'
    code : str
        Code name: 'Bensch', 'CLOUDY', 'HTBKW', 'KOSMA', 'Leiden',
                   'Meudon', 'Sternberg', 'UCL_PDR'

    Returns
    -------
    PDRModelOutput
        Benchmark data in standard format

    Raises
    ------
    FileNotFoundError
        If JSON file for model/code combination not found
    ValueError
        If model or code name is invalid

    Examples
    --------
    >>> # Load KOSMA-tau data for model F1
    >>> kosma_f1 = load_benchmark_data('F1', 'KOSMA')
    >>> print(kosma_f1.n_points)
    205
    >>> print(list(kosma_f1.densities.keys()))
    ['C', 'C+', 'CO', 'CH', 'H', 'H2', 'O', 'OH']
    """
    data_dir = get_data_directory()
    json_file = data_dir / model / f"{code}.json"

    if not json_file.exists():
        available_codes = list_available_codes(model)
        raise FileNotFoundError(
            f"Data file not found: {json_file}\n"
            f"Available codes for {model}: {available_codes}"
        )

    # Load JSON
    with open(json_file, 'r') as f:
        data = json.load(f)

    # Extract coordinates
    coords = data['coordinates']
    depth = np.array(coords['depth'])
    av = np.array(coords['av'])

    # Optional av_eff
    av_eff = np.array(coords['av_eff']) if 'av_eff' in coords else None

    # Extract densities
    densities = {
        species: np.array(values)
        for species, values in data.get('densities', {}).items()
    }

    # Extract column densities
    columns = {
        species: np.array(values)
        for species, values in data.get('columns', {}).items()
    }

    # Extract photorates
    photo_rates = {
        rate: np.array(values)
        for rate, values in data.get('photo_rates', {}).items()
    }

    # Extract temperatures
    temps = data.get('temperatures', {})
    gas_temp = np.array(temps['gas']) if temps.get('gas') else None
    dust_temp = np.array(temps['dust']) if temps.get('dust') else None

    # Extract heating/cooling rates
    hc_data = data.get('heating_cooling', {})

    heating_rates = {}
    cooling_rates = {}

    for key, values in hc_data.items():
        arr = np.array(values)
        # Classify as heating or cooling based on typical naming
        if any(h in key for h in ['PE', 'heating', 'formation', 'cosmic']):
            heating_rates[key] = arr
        else:
            cooling_rates[key] = arr

    # Extract surface brightness
    surface_brightness = data.get('surface_brightness', {})

    # Create PDRModelOutput
    return PDRModelOutput(
        depth=depth,
        av=av,
        n_points=len(depth),
        av_eff=av_eff,
        densities=densities,
        columns=columns,
        photo_rates=photo_rates,
        gas_temperature=gas_temp,
        dust_temperature=dust_temp,
        heating_rates=heating_rates,
        cooling_rates=cooling_rates,
        surface_brightness=surface_brightness,
        model_name=f"Benchmark-{model}",
        code_version=code,
        available_species=sorted(densities.keys())
    )


def load_benchmark_ensemble(model: str) -> Dict[str, PDRModelOutput]:
    """
    Load all codes for a model to create an ensemble.

    Parameters
    ----------
    model : str
        Model name: 'F1', 'F2', 'F3', 'F4', 'V1', 'V2', 'V3', 'V4'

    Returns
    -------
    dict
        Dictionary mapping code names to PDRModelOutput objects

    Examples
    --------
    >>> # Load all codes for model F1
    >>> ensemble = load_benchmark_ensemble('F1')
    >>> print(f"Loaded {len(ensemble)} codes")
    Loaded 11 codes
    >>> print(list(ensemble.keys()))
    ['Bensch', 'CLOUDY', 'COSTAR', 'HTBKW', ...]
    """
    codes = list_available_codes(model)
    ensemble = {}

    for code in codes:
        try:
            ensemble[code] = load_benchmark_data(model, code)
        except Exception as e:
            print(f"Warning: Failed to load {code} for {model}: {e}")
            continue

    return ensemble


def get_model_parameters(model: str) -> Dict:
    """
    Get physical parameters for a benchmark model.

    Parameters
    ----------
    model : str
        Model name: 'F1', 'F2', 'F3', 'F4', 'V1', 'V2', 'V3', 'V4'

    Returns
    -------
    dict
        Model parameters including density, radiation field, temperatures

    Examples
    --------
    >>> params = get_model_parameters('F1')
    >>> print(params)
    {'type': 'fixed_temperature',
     'density': 316.0,
     'chi': 10.0,
     'T_gas': 50.0,
     'T_dust': 20.0}
    """
    # Fixed temperature models (F1-F4)
    fixed_models = {
        'F1': {'density': 3.16e2, 'chi': 1e1, 'T_gas': 50.0, 'T_dust': 20.0},
        'F2': {'density': 3.16e2, 'chi': 1e5, 'T_gas': 50.0, 'T_dust': 20.0},
        'F3': {'density': 3.16e5, 'chi': 1e1, 'T_gas': 50.0, 'T_dust': 20.0},
        'F4': {'density': 3.16e5, 'chi': 1e5, 'T_gas': 50.0, 'T_dust': 20.0},
    }

    # Variable temperature models (V1-V4)
    variable_models = {
        'V1': {'density': 3.16e2, 'chi': 1e1, 'calculate_T': True},
        'V2': {'density': 3.16e2, 'chi': 1e5, 'calculate_T': True},
        'V3': {'density': 3.16e5, 'chi': 1e1, 'calculate_T': True},
        'V4': {'density': 3.16e5, 'chi': 1e5, 'calculate_T': True},
    }

    if model in fixed_models:
        params = fixed_models[model].copy()
        params['type'] = 'fixed_temperature'
    elif model in variable_models:
        params = variable_models[model].copy()
        params['type'] = 'variable_temperature'
    else:
        raise ValueError(
            f"Unknown model: {model}. "
            f"Available: {list(fixed_models.keys()) + list(variable_models.keys())}"
        )

    return params
