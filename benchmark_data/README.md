# Benchmark Data

This directory contains the complete Röllig et al. (2007) PDR benchmark dataset.

## Directory Structure

```
benchmark_data/
├── json/                       # Processed benchmark data (ready to use)
│   ├── F1/                     # Fixed temp, low n, low χ
│   ├── F2/                     # Fixed temp, low n, high χ
│   ├── F3/                     # Fixed temp, high n, low χ
│   ├── F4/                     # Fixed temp, high n, high χ
│   ├── V1/                     # Variable temp, low n, low χ
│   ├── V2/                     # Variable temp, low n, high χ
│   ├── V3/                     # Variable temp, high n, low χ
│   └── V4/                     # Variable temp, high n, high χ
├── mathematica/                # Original Mathematica package
│   └── PDRBenchmarkTools.m     # Complete dataset (13 MB)
├── raw/                        # Raw data from benchmark website (optional)
└── README.md                   # This file
```

## JSON Data Format

Each JSON file contains complete model output for one code and one model:

```json
{
  "model": "F1",
  "code": "KOSMA",
  "metadata": {
    "n_points": 205,
    "species_list": ["H", "H2", "C+", "C", "CO", "CH", "OH", "O"],
    "source": "Röllig et al. (2007)"
  },
  "coordinates": {
    "depth": [0.0, 1.0e14, 2.0e14, ...],
    "av": [0.0001, 0.01, 0.1, 1.0, ...],
    "av_eff": [0.0001, 0.01, 0.1, 1.0, ...]
  },
  "densities": {
    "H2": [1.0e2, 1.0e3, 1.0e4, ...],
    "CO": [1.0e-4, 1.0e-3, 1.0e-2, ...],
    ...
  },
  "columns": {
    "H2": [1.0e18, 1.0e19, 1.0e20, ...],
    ...
  },
  "temperatures": {
    "gas": [50, 50, 50, ...],       // F models: fixed
    "dust": [20, 20, 20, ...]       // V models: calculated
  },
  "photo_rates": {
    "H2_diss": [1.0e-10, 1.0e-11, ...],
    "CO_diss": [1.0e-10, 1.0e-11, ...],
    "C_ion": [1.0e-9, 1.0e-10, ...]
  },
  "heating_cooling": {
    "PE": [1.0e-24, 1.0e-25, ...],
    "CII158": [-1.0e-24, -1.0e-25, ...],
    ...
  },
  "surface_brightness": {
    "CII_158um": 5.22e-05,
    "OI_63um": 1.76e-05,
    "OI_146um": 1.02e-06,
    "CI_610um": 1.16e-06,
    "CI_370um": 2.20e-06
  }
}
```

## Available Data

### Participating Codes (8)

| Code | Full Name | Reference |
|------|-----------|-----------|
| **Bensch** | Bensch et al. code | Bensch et al. (2003) |
| **CLOUDY** | CLOUDY spectral synthesis | Ferland et al. (2013) |
| **HTBKW** | Hollenbach, Tielens, Brauher, Kaufman, Werner | Kaufman et al. (1999) |
| **KOSMA** | KOSMA-τ PDR code | Röllig et al. (2006) |
| **Leiden** | Leiden PDR code | Jansen et al. (1995) |
| **Meudon** | Meudon PDR code | Le Petit et al. (2006) |
| **Sternberg** | Sternberg & Dalgarno code | Sternberg & Dalgarno (1995) |
| **UCL_PDR** | UCL PDR code | Bell et al. (2006) |

**Note:** Three codes (COSTAR, Meijerink, Morata) participated but don't have surface brightness data.

### Quantities Available

#### Chemistry (spatial profiles)
- **Densities** [cm⁻³]: H, H₂, C⁺, C, CO, CH, OH, O
- **Column densities** [cm⁻²]: Same species as densities

#### Thermodynamics
- **Gas temperature** [K]: Fixed (F models) or calculated (V models)
- **Dust temperature** [K]: Fixed (F models) or calculated (V models)

#### Photochemistry
- **H₂ photodissociation rate** [s⁻¹]
- **CO photodissociation rate** [s⁻¹]
- **C photoionization rate** [s⁻¹]

#### Energy Balance
- **Heating processes** [erg cm⁻³ s⁻¹]:
  - Photoelectric heating (dust grains)
  - Cosmic ray heating
  - H₂ formation heating
  - Chemical heating
  - Gas-grain energy exchange

- **Cooling processes** [erg cm⁻³ s⁻¹]:
  - [CII] 158 μm fine structure
  - [OI] 63, 146 μm fine structure
  - [CI] 370, 610 μm fine structure
  - CO rotational lines
  - H₂ vibrational/rotational lines
  - Gas-grain energy exchange

#### Observables
- **Surface brightness** [erg cm⁻² s⁻¹ sr⁻¹]:
  - [CII] 158 μm
  - [OI] 63 μm
  - [OI] 146 μm
  - [CI] 610 μm
  - [CI] 370 μm

## Model Parameters

### Fixed Temperature Models (F1-F4)

| Model | n_H [cm⁻³] | χ (ISRF units) | T_gas [K] | T_dust [K] |
|-------|------------|----------------|-----------|------------|
| **F1** | 3.16 × 10² | 10 | 50 | 20 |
| **F2** | 3.16 × 10² | 10⁵ | 50 | 20 |
| **F3** | 3.16 × 10⁵ | 10 | 50 | 20 |
| **F4** | 3.16 × 10⁵ | 10⁵ | 50 | 20 |

### Variable Temperature Models (V1-V4)

| Model | n_H [cm⁻³] | χ (ISRF units) | Temperature |
|-------|------------|----------------|-------------|
| **V1** | 3.16 × 10² | 10 | Calculated |
| **V2** | 3.16 × 10² | 10⁵ | Calculated |
| **V3** | 3.16 × 10⁵ | 10 | Calculated |
| **V4** | 3.16 × 10⁵ | 10⁵ | Calculated |

### Common Parameters (All Models)

- **Geometry:** Plane-parallel slab
- **Radiation field:** Draine (1978) ISRF scaled by χ
- **Cosmic ray ionization rate:** ζ = 5 × 10⁻¹⁷ s⁻¹
- **Element abundances:**
  - He/H = 0.1
  - C/H = 1.0 × 10⁻⁴
  - O/H = 3.0 × 10⁻⁴
  - Si/H = 3.17 × 10⁻⁶
- **Dust:** MRN grain size distribution
- **Chemistry:** Standard PDR network (see benchmark paper)

## Data Sources

### Primary Source
**Röllig et al. (2007)**, *A photon dominated region code comparison study*
Astronomy & Astrophysics, 467, 187-206
DOI: [10.1051/0004-6361:20065918](https://doi.org/10.1051/0004-6361:20065918)
arXiv: [astro-ph/0702230](https://arxiv.org/abs/astro-ph/0702230)

### Benchmark Website
https://lecture.ph1.uni-koeln.de/pdr-comparison/

Original data files organized by code are available at:
https://lecture.ph1.uni-koeln.de/pdr-comparison/POST_BENCHMARK/DATA/

## Data Quality Notes

### Surface Brightness Data
- **Available:** 8 codes (Bensch, CLOUDY, HTBKW, KOSMA, Leiden, Meudon, Sternberg, UCL_PDR)
- **Not available:** 3 codes (COSTAR, Meijerink, Morata)
- **Special cases:**
  - HTBKW, KOSMA: V model files use F5-F8 naming convention
  - UCL_PDR: V2 model has no surface brightness data
  - Meudon: All models in single table file `meudon_mod1-8.cool`
  - Sternberg: Surface brightness in last row of `fort.47`, columns 3-7

### Data Gaps
Some codes don't provide all quantities for all models:
- O₂ density: Not provided by any code
- Electron density: Limited availability
- Ionized species (He⁺, H⁺, H₃⁺): Limited availability

### Spatial Resolution
Different codes use different spatial grids:
- Number of points: ~100-300
- AV range: 10⁻⁴ to 10 mag (typical)
- Interpolation recommended for direct comparison

## Using the Data

### With pdr-benchmark Package (Recommended)
```python
from pdr_benchmark import load_benchmark_data, load_benchmark_ensemble

# Load specific code
kosma_f1 = load_benchmark_data('F1', 'KOSMA')

# Load all codes for ensemble
ensemble_f1 = load_benchmark_ensemble('F1')
```

### Direct JSON Loading
```python
import json
import numpy as np

with open('benchmark_data/json/F1/KOSMA.json', 'r') as f:
    data = json.load(f)

av = np.array(data['coordinates']['av'])
h2_density = np.array(data['densities']['H2'])
```

## Citation

If you use this benchmark data, please cite:

```bibtex
@ARTICLE{2007A&A...467..187R,
  author = {{R{\"o}llig}, M. and {Abel}, N.~P. and {Bell}, T. and
            {Bensch}, F. and {Black}, J. and {Ferland}, G.~J. and
            others},
  title = "{A photon dominated region code comparison study}",
  journal = {A\&A},
  year = 2007,
  volume = {467},
  pages = {187-206},
  doi = {10.1051/0004-6361:20065918}
}
```

## License

The benchmark data is provided for scientific research under the terms
described in Röllig et al. (2007).

The JSON processing and packaging are provided under MIT License.
