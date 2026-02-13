# Contributing to pdr-benchmark

Thank you for your interest in contributing to `pdr-benchmark`!  This package aims to make PDR benchmark data accessible to the community.

## Ways to Contribute

### 1. Add Your PDR Code
The most valuable contribution is adding a loader for your PDR code!

**Steps:**
1. Create a loader function in `pdr_benchmark/loaders/your_code.py`
2. Map your code's output to `PDRModelOutput` format
3. Add an example showing how to use your loader
4. Submit a pull request

See [docs/how_to_add_code.md](docs/how_to_add_code.md) for detailed instructions.

### 2. Report Issues
Found a bug or data inconsistency? Please open an issue:
- Describe the problem clearly
- Include code to reproduce
- Specify package version and Python version

### 3. Improve Documentation
- Fix typos or unclear explanations
- Add examples
- Improve API documentation

### 4. Add Features
Ideas for new features:
- Additional comparison metrics
- More visualization options
- Extended analysis tools
- Support for additional benchmark datasets

## Development Workflow

### Setup Development Environment

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/pdr-benchmark.git
cd pdr-benchmark

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or: venv\Scripts\activate  # Windows

# Install in development mode with dev dependencies
pip install -e ".[dev]"
```

### Code Style

We use:
- **Black** for code formatting (line length: 88)
- **Flake8** for linting
- **Type hints** where appropriate (but not required)

Format your code before committing:
```bash
black pdr_benchmark/ examples/
flake8 pdr_benchmark/ examples/
```

### Testing

Run tests before submitting:
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=pdr_benchmark --cov-report=html

# Run specific test
pytest tests/test_data_loading.py
```

Add tests for new features:
- Place tests in `tests/` directory
- Use `test_*.py` naming convention
- Test both normal and edge cases

### Documentation

Update documentation for new features:
- Add docstrings (NumPy style)
- Update relevant `.md` files in `docs/`
- Add examples if appropriate

## Pull Request Process

1. **Fork** the repository
2. **Create a branch** for your feature:
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Write clear commit messages
   - Keep commits atomic (one logical change per commit)

4. **Test your changes**
   ```bash
   pytest
   ```

5. **Update documentation**
   - Add/update docstrings
   - Update relevant markdown files

6. **Submit pull request**
   - Describe what changed and why
   - Reference any related issues
   - Ensure CI checks pass

## Commit Message Guidelines

Use clear, descriptive commit messages:

```
Add loader for Meudon PDR code

- Create pdr_benchmark/loaders/meudon.py
- Add example showing Meudon usage
- Update README with Meudon in supported codes list
```

Format:
- First line: Brief summary (50 chars or less)
- Blank line
- Detailed description if needed
- Reference issues: "Fixes #123" or "Related to #456"

## Code of Conduct

### Our Standards

**Be respectful and inclusive:**
- Use welcoming and inclusive language
- Respect differing viewpoints and experiences
- Accept constructive criticism gracefully
- Focus on what's best for the community

**Be collaborative:**
- Share knowledge and help others
- Give credit where it's due
- Ask questions when uncertain

**Be professional:**
- Keep discussions focused on technical merit
- Avoid personal attacks or inflammatory language

### Scope

This code of conduct applies to:
- GitHub issues and pull requests
- Code comments and documentation
- Community interactions

### Enforcement

Violations can be reported to [maintainer contact]. All complaints will be reviewed and investigated.

## Adding a PDR Code Loader

The most common contribution is adding support for a new PDR code. Here's a template:

```python
# pdr_benchmark/loaders/your_code.py

from ..core import PDRModelOutput
import numpy as np

def load_your_code_output(output_file):
    """
    Load YourCode PDR model output.

    Parameters
    ----------
    output_file : str
        Path to YourCode output file

    Returns
    -------
    PDRModelOutput
        Model output in standard format

    Examples
    --------
    >>> from pdr_benchmark.loaders.your_code import load_your_code_output
    >>> output = load_your_code_output('model_output.dat')
    """
    # Read your format (implement this)
    data = read_your_format(output_file)

    # Map to PDRModelOutput
    return PDRModelOutput(
        depth=data['depth'],
        av=data['av'],
        n_points=len(data['depth']),
        densities={
            'H2': data['n_H2'],
            'CO': data['n_CO'],
            # ... map all your species
        },
        gas_temperature=data.get('T_gas'),
        model_name="YourCode",
        code_version=data.get('version')
    )
```

## Questions?

- Open an issue for technical questions
- Check existing issues and documentation first
- Be patient - this is a community project

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

**Thank you for contributing to pdr-benchmark!**
