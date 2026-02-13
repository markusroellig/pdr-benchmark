# Setup Instructions for pdr-benchmark Repository

This document explains how to initialize the GitHub repository and publish the package.

## Repository Structure

```
pdr-benchmark/
├── README.md                          # Main documentation
├── LICENSE                            # MIT License
├── CONTRIBUTING.md                    # Contribution guidelines
├── SETUP_INSTRUCTIONS.md              # This file
├── .gitignore                         # Git ignore rules
├── pyproject.toml                     # Modern Python packaging
├── setup.py                           # Backward compatibility
│
├── pdr_benchmark/                     # Main Python package
│   ├── __init__.py                    # Package initialization
│   ├── core.py                        # PDRModelOutput class
│   ├── data.py                        # Data loading functions
│   ├── ensemble.py                    # Ensemble statistics
│   ├── comparison.py                  # Comparison metrics
│   └── loaders/                       # Code-specific loaders
│       ├── __init__.py
│       └── (future: kosma_tau.py, meudon.py, etc.)
│
├── benchmark_data/                    # Complete benchmark dataset
│   ├── README.md                      # Data documentation
│   ├── json/                          # 84 JSON files (F1-V4 × codes)
│   ├── mathematica/                   # PDRBenchmarkTools.m (13 MB)
│   └── raw/                           # Raw data (to be added)
│
├── examples/                          # Usage examples
│   ├── 01_basic_usage.py
│   ├── 02_ensemble_comparison.py
│   └── 03_multi_model_comparison.py
│
├── docs/                              # Documentation (to be created)
│   ├── api_reference.md
│   ├── data_format.md
│   ├── benchmark_models.md
│   ├── physics_notes.md
│   └── how_to_add_code.md
│
└── tests/                             # Unit tests (to be created)
    ├── test_core.py
    ├── test_data_loading.py
    ├── test_ensemble.py
    └── test_comparison.py
```

---

## Step 1: Create GitHub Repository

### Option A: GitHub Website
1. Go to https://github.com/new
2. Repository name: `pdr-benchmark`
3. Description: "Tools for PDR Benchmark Data Analysis (Röllig et al. 2007)"
4. Public repository
5. **DO NOT** initialize with README, .gitignore, or license (we already have these)
6. Click "Create repository"

### Option B: GitHub CLI
```bash
cd /home/roellig/pdr/pdr/pdr-benchmark
gh repo create pdr-benchmark --public --description "Tools for PDR Benchmark Data Analysis (Röllig et al. 2007)"
```

---

## Step 2: Initialize Git and Push

```bash
cd /home/roellig/pdr/pdr/pdr-benchmark

# Initialize git
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: pdr-benchmark package with complete dataset

- Core PDRModelOutput data structure
- Data loading functions for benchmark JSON files
- Ensemble statistics computation
- Code comparison metrics
- Complete benchmark dataset (84 JSON files + Mathematica package)
- Usage examples and documentation
- MIT License
"

# Add remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/pdr-benchmark.git

# Push to GitHub
git branch -M main
git push -u origin main
```

---

## Step 3: Verify Upload

Check that everything uploaded correctly:

```bash
# View remote repository
gh repo view --web

# Or visit: https://github.com/YOUR_USERNAME/pdr-benchmark
```

**Verify these files are present:**
- ✓ README.md displays on main page
- ✓ LICENSE shows MIT
- ✓ benchmark_data/ directory with json/, mathematica/ subdirectories
- ✓ examples/ directory with 3 Python scripts
- ✓ pdr_benchmark/ package directory

---

## Step 4: Add Topics and Description

On GitHub repository page:
1. Click "⚙️" next to "About"
2. Add topics:
   - `astrophysics`
   - `astrochemistry`
   - `pdr`
   - `photon-dominated-region`
   - `benchmark`
   - `interstellar-medium`
   - `python`
3. Update website to: https://lecture.ph1.uni-koeln.de/pdr-comparison/

---

## Step 5: Test Installation

Test that the package can be installed:

```bash
# Create test environment
python -m venv test_env
source test_env/bin/activate

# Install from local directory
cd /home/roellig/pdr/pdr/pdr-benchmark
pip install -e .

# Test import
python -c "from pdr_benchmark import load_benchmark_data; print('Success!')"

# Run examples
cd examples
python 01_basic_usage.py
python 02_ensemble_comparison.py
python 03_multi_model_comparison.py

# Deactivate and remove test environment
deactivate
rm -rf test_env
```

---

## Step 6: Create Release (Optional)

Once you've verified everything works:

```bash
# Tag version
git tag -a v0.1.0 -m "Initial release: Complete PDR benchmark dataset and tools"

# Push tag
git push origin v0.1.0
```

Then on GitHub:
1. Go to "Releases"
2. Click "Draft a new release"
3. Choose tag: v0.1.0
4. Release title: "v0.1.0 - Initial Release"
5. Description:
   ```markdown
   ## Initial Release

   Complete PDR benchmark dataset and analysis tools.

   ### Features
   - Complete Röllig et al. (2007) benchmark data (84 JSON files)
   - PDRModelOutput standard interface
   - Ensemble statistics computation
   - Code comparison metrics
   - Usage examples and documentation

   ### Installation
   ```bash
   pip install git+https://github.com/YOUR_USERNAME/pdr-benchmark.git
   ```
   ```
6. Click "Publish release"

---

## Step 7: Enable GitHub Pages (Optional)

For hosting documentation:

1. Create `docs/` branch:
   ```bash
   git checkout --orphan gh-pages
   git rm -rf .
   echo "# PDR Benchmark Documentation" > index.md
   git add index.md
   git commit -m "Initial documentation"
   git push origin gh-pages
   git checkout main
   ```

2. On GitHub: Settings → Pages → Source: gh-pages branch

---

## Step 8: Add Collaborators (Optional)

Settings → Collaborators → Add people

Suggested collaborators:
- Original benchmark team members
- PDR code maintainers
- Active PDR modeling community members

---

## Step 9: Create Issues/Projects (Optional)

Create initial issues for:
- [ ] Add KOSMA-tau loader
- [ ] Add Meudon loader
- [ ] Add visualization module
- [ ] Write comprehensive tests
- [ ] Create API documentation
- [ ] Add more examples

---

## Optional Enhancements

### Add CI/CD with GitHub Actions

Create `.github/workflows/tests.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ['3.8', '3.9', '3.10', '3.11']

    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}
    - name: Install dependencies
      run: |
        pip install -e ".[dev]"
    - name: Run tests
      run: |
        pytest --cov=pdr_benchmark
```

### Publish to PyPI

When ready for wider distribution:

```bash
# Build package
python -m build

# Upload to PyPI
python -m twine upload dist/*
```

Then users can install with:
```bash
pip install pdr-benchmark
```

---

## Maintenance Checklist

**After initial setup:**
- [ ] Repository created on GitHub
- [ ] All files pushed
- [ ] Topics and description added
- [ ] Installation tested
- [ ] Examples run successfully
- [ ] README displays correctly

**Optional:**
- [ ] Release v0.1.0 created
- [ ] GitHub Pages enabled
- [ ] CI/CD configured
- [ ] Collaborators added
- [ ] Issues created

---

## Getting Help

**Problems with setup:**
- Check git status: `git status`
- Check remote: `git remote -v`
- Check GitHub repository settings

**Problems with package:**
- Test import: `python -c "import pdr_benchmark"`
- Check installation: `pip show pdr-benchmark`
- Verify data directory: `ls benchmark_data/json/`

---

## Contact

For questions about repository setup, open an issue on GitHub or contact repository maintainers.

---

**Ready to publish!** 🚀

The repository is complete and ready to share with the PDR modeling community.
