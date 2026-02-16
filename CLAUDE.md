# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

`pdr-benchmark` is a Python package for working with Photon-Dominated Region (PDR) benchmark data from Röllig et al. (2007). It provides standardized tools for loading, comparing, and visualizing PDR model outputs across different codes.

**Core Purpose**: Enable comparison of PDR codes against benchmark data through a unified interface (`PDRModelOutput`) that abstracts code-specific output formats.

## Development Commands

### Installation
```bash
# Install in development mode with all dependencies
pip install -e ".[dev]"

# Install only package dependencies
pip install -e .
```

### Testing
```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=pdr_benchmark --cov-report=html

# Run specific test file
pytest tests/test_data_loading.py

# Run specific test function
pytest tests/test_data_loading.py::test_load_benchmark_data
```

### Code Quality
```bash
# Format code (line length: 88)
black pdr_benchmark/ examples/

# Lint code
flake8 pdr_benchmark/ examples/

# Type checking (optional - not strictly enforced)
mypy pdr_benchmark/
```

### Running Examples
```bash
# Run example scripts from repository root
python examples/01_basic_usage.py
python examples/02_ensemble_comparison.py
python examples/03_multi_model_comparison.py
python examples/04_chemistry_code_comparison.py
```

## Architecture

### Core Data Structure
**`PDRModelOutput`** ([pdr_benchmark/core.py](pdr_benchmark/core.py)) is the central abstraction:
- Standardized interface for any PDR code's output
- Contains: coordinates (depth, av), densities, temperatures, heating/cooling rates, surface brightness
- Key method: `interpolate_to_av()` for regridding to common AV grid (essential for ensemble comparisons)
- Generic accessor: `get_quantity('densities.H2')` uses dot notation to access nested data

### Module Organization
```
pdr_benchmark/
├── core.py           # PDRModelOutput, EnsembleStats, ComparisonMetrics dataclasses
├── data.py           # Loading benchmark JSON data
├── ensemble.py       # Ensemble statistics (median, percentiles across codes)
├── comparison.py     # Comparison metrics and validation
└── loaders/          # Code-specific loaders (for adding new PDR codes)
```

### Data Flow Pattern
1. **Load**: JSON → `load_benchmark_data()` → `PDRModelOutput`
2. **Ensemble**: Multiple `PDRModelOutput` → `load_benchmark_ensemble()` → `Dict[code, PDRModelOutput]`
3. **Compare**: User code + ensemble → `compare_to_benchmark()` → `ComparisonMetrics`

### Benchmark Data Structure
```
benchmark_data/
├── json/              # Processed JSON data (used by package)
│   ├── F1/           # Fixed temp, n=3.16e2, χ=10
│   ├── F2/           # Fixed temp, n=3.16e2, χ=1e5
│   ├── F3/           # Fixed temp, n=3.16e5, χ=10
│   ├── F4/           # Fixed temp, n=3.16e5, χ=1e5
│   ├── V1/           # Variable temp, n=3.16e2, χ=10
│   ├── V2/           # Variable temp, n=3.16e2, χ=1e5
│   ├── V3/           # Variable temp, n=3.16e5, χ=10
│   └── V4/           # Variable temp, n=3.16e5, χ=1e5
│       └── {CodeName}.json  # e.g., KOSMA.json, Meudon.json
├── raw/              # Original data files from benchmark website
└── mathematica/      # Original Mathematica package (13 MB)
```

**Key point**: Data is stored in `benchmark_data/json/{model}/{code}.json` with standardized structure. The package loads this via `get_data_directory()` which resolves paths relative to package installation.

### JSON Data Format
Each JSON file contains:
```json
{
  "coordinates": {"depth": [...], "av": [...], "av_eff": [...]},
  "densities": {"H2": [...], "CO": [...], "C+": [...], ...},
  "columns": {...},
  "photo_rates": {"H2_diss": [...], "CO_diss": [...], "C_ion": [...]},
  "temperatures": {"gas": [...], "dust": [...]},
  "heating_cooling": {...},
  "surface_brightness": {"CII_158um": 1.23e-4, ...}
}
```

## Important Conventions

### Species Naming
- Use standard chemical notation: `H2`, `CO`, `C+`, `O`, `OH`, etc.
- Dict keys in `densities`, `columns` use these exact names
- Heating/cooling keys: descriptive names like `photoelectric`, `CO_rotation`, `C+_fine_structure`

### Interpolation Strategy
- **Densities/rates**: Log-log interpolation (quantities span many orders of magnitude)
- **Temperatures**: Linear interpolation
- **Surface brightness**: No interpolation (integrated values, not depth-dependent)
- Always use `PDRModelOutput.interpolate_to_av()` rather than manual interpolation

### Model Naming
- Benchmark models: `F1-F4` (fixed temp), `V1-V4` (variable temp)
- Code names: `KOSMA`, `Meudon`, `CLOUDY`, `UCL_PDR`, `Leiden`, `Sternberg`, `Bensch`, `HTBKW`, `COSTAR`, `Meijerink`, `Morata`
- When creating `PDRModelOutput`: use `model_name="Benchmark-F1"`, `code_version="KOSMA"`

### Adding New PDR Code Loaders
When creating a loader for a new PDR code:
1. Create `pdr_benchmark/loaders/{code_name}.py`
2. Write `load_{code_name}_output(file_path) -> PDRModelOutput`
3. Map code's native output format to `PDRModelOutput` fields
4. Handle missing data gracefully (use `None` or empty dicts)
5. Add example showing usage

See [CONTRIBUTING.md](CONTRIBUTING.md) for template and detailed instructions.

## Testing Strategy

### Test Organization
- Place tests in `tests/test_{module}.py`
- Use pytest fixtures for loading common test data
- Test both normal cases and edge cases (missing data, invalid inputs)

### Key Areas to Test
- Data loading: verify JSON parsing, array shapes, metadata
- Interpolation: test regridding, extrapolation behavior, log vs linear
- Ensemble statistics: verify median/percentile calculations
- Comparison metrics: validate deviation calculations, threshold logic
- Custom loaders: ensure correct mapping to PDRModelOutput

### Running Subset of Tests
```bash
# Test specific module
pytest tests/test_data.py

# Test with keyword matching
pytest -k "ensemble"

# Verbose output
pytest -v
```

## Code Style Guidelines

### Formatting (Black defaults)
- Line length: 88 characters
- Use double quotes for strings
- Auto-format before committing: `black pdr_benchmark/ examples/`

### Type Hints
- Use type hints in function signatures where helpful
- Not strictly required everywhere (mypy not enforced)
- Example: `def load_benchmark_data(model: str, code: str) -> PDRModelOutput:`

### Docstrings (NumPy style)
```python
def function_name(param1, param2):
    """
    Brief one-line description.

    Longer description if needed.

    Parameters
    ----------
    param1 : type
        Description
    param2 : type
        Description

    Returns
    -------
    return_type
        Description

    Examples
    --------
    >>> result = function_name('value1', 'value2')
    """
```

## Dependencies

### Core Runtime
- `numpy>=1.20.0` - Array operations
- `scipy>=1.7.0` - Interpolation (used in `interpolate_to_av()`)
- `matplotlib>=3.3.0` - Plotting

### Development
- `pytest>=7.0` - Testing framework
- `pytest-cov>=3.0` - Coverage reports
- `black>=22.0` - Code formatting
- `flake8>=4.0` - Linting
- `mypy>=0.950` - Type checking

### Python Version
Requires Python >=3.8 (uses dataclasses from stdlib)

## Git Workflow

The repository follows standard Git practices:
- Main branch: `main`
- Feature branches: `feature/description` or `fix/description`
- Commit messages: Follow format in [CONTRIBUTING.md](CONTRIBUTING.md)

## Reference Documentation

- [README.md](README.md) - User-facing documentation and quick start
- [CONTRIBUTING.md](CONTRIBUTING.md) - Contribution guidelines and code templates
- [docs/](docs/) - Detailed documentation (API, data formats, physics)
- Original paper: Röllig et al. (2007) A&A 467, 187
- Benchmark website: https://lecture.ph1.uni-koeln.de/pdr-comparison/
