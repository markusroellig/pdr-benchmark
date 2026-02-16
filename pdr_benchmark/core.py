"""
Core data structures for PDR model outputs.

The PDRModelOutput class provides a standardized interface that any PDR code
can populate via a custom loader function.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
import numpy as np


@dataclass
class PDRModelOutput:
    """
    Standard interface for PDR code output.

    All PDR codes output fundamentally the same physical quantities.
    Each code team writes a loader function that populates this structure.

    Attributes
    ----------
    depth : np.ndarray
        Physical depth into cloud [cm]
    av : np.ndarray
        Visual extinction [mag]
    n_points : int
        Number of spatial points
    av_eff : np.ndarray, optional
        Effective AV (used by some codes like KOSMA-tau, Bensch)
    densities : dict
        Species number densities [cm⁻³]
        Keys: 'H2', 'H', 'C+', 'C', 'CO', 'O', 'OH', 'CH', etc.
    columns : dict
        Species column densities [cm⁻²]
        Keys: same as densities
    photo_rates : dict
        Photodissociation/photoionization rates [s⁻¹]
        Standard keys: 'H2_diss', 'CO_diss', 'C_ion'
    gas_temperature : np.ndarray, optional
        Gas temperature [K]
    dust_temperature : np.ndarray, optional
        Dust temperature [K]
    heating_rates : dict
        Individual heating processes [erg cm⁻³ s⁻¹]
        Standard keys: 'photoelectric', 'cosmic_ray', 'H2_formation',
                      'chemical', 'gas_grain', 'total'
    cooling_rates : dict
        Individual cooling processes [erg cm⁻³ s⁻¹]
        Standard keys: 'CO_rotation', 'C+_fine_structure', 'H2O_rotation',
                      'OI_fine_structure', 'gas_grain', 'total'
    surface_brightness : dict
        Emergent line surface brightness [erg cm⁻² s⁻¹ sr⁻¹]
        Standard keys: 'CO(J=1-0)', 'CO(J=2-1)', 'CII_158um',
                      'OI_63um', 'OI_146um', 'CI_610um', 'CI_370um'
    model_name : str
        Model identifier (e.g., "KOSMA-tau", "Meudon", "Benchmark-F1")
    code_version : str, optional
        Code version string
    available_species : list
        List of species names available in densities
    """

    # Mandatory: Spatial coordinates
    depth: np.ndarray
    av: np.ndarray
    n_points: int

    # Optional: Extended coordinates
    av_eff: Optional[np.ndarray] = None

    # Chemistry
    densities: Dict[str, np.ndarray] = field(default_factory=dict)
    columns: Dict[str, np.ndarray] = field(default_factory=dict)

    # Photochemistry
    photo_rates: Dict[str, np.ndarray] = field(default_factory=dict)

    # Thermodynamics
    gas_temperature: Optional[np.ndarray] = None
    dust_temperature: Optional[np.ndarray] = None

    # Heating processes
    heating_rates: Dict[str, np.ndarray] = field(default_factory=dict)

    # Cooling processes
    cooling_rates: Dict[str, np.ndarray] = field(default_factory=dict)

    # Observables
    surface_brightness: Dict[str, float] = field(default_factory=dict)

    # Metadata
    model_name: str = "Unknown"
    code_version: Optional[str] = None
    available_species: List[str] = field(default_factory=list)

    def __post_init__(self):
        """Validate and populate metadata after initialization."""
        # Validate array lengths
        if len(self.depth) != self.n_points:
            raise ValueError(
                f"depth array length ({len(self.depth)}) "
                f"does not match n_points ({self.n_points})"
            )
        if len(self.av) != self.n_points:
            raise ValueError(
                f"av array length ({len(self.av)}) "
                f"does not match n_points ({self.n_points})"
            )

        # Populate available species list
        if not self.available_species:
            self.available_species = sorted(self.densities.keys())

    def get_quantity(self, quantity_name: str) -> Optional[np.ndarray]:
        """
        Generic accessor for any quantity by name.

        Parameters
        ----------
        quantity_name : str
            Quantity path in dot notation, e.g.:
            'densities.H2', 'heating_rates.photoelectric', 'gas_temperature'

        Returns
        -------
        np.ndarray or None
            Quantity array if available, None otherwise

        Examples
        --------
        >>> output.get_quantity('densities.H2')
        array([1.e4, 1.e5, 1.e6, ...])
        >>> output.get_quantity('heating_rates.photoelectric')
        array([1.e-24, 1.e-25, ...])
        """
        parts = quantity_name.split('.')

        if len(parts) == 1:
            # Simple attribute (e.g., 'gas_temperature')
            return getattr(self, parts[0], None)
        elif len(parts) == 2:
            # Dictionary access (e.g., 'densities.H2')
            container = getattr(self, parts[0], None)
            if container is None:
                return None
            return container.get(parts[1], None)
        else:
            raise ValueError(
                f"Invalid quantity name: {quantity_name}. "
                "Use 'attribute' or 'dict.key' format."
            )

    def has_quantity(self, quantity_name: str) -> bool:
        """
        Check if quantity is available.

        Parameters
        ----------
        quantity_name : str
            Quantity path in dot notation

        Returns
        -------
        bool
            True if quantity exists and is not None
        """
        quantity = self.get_quantity(quantity_name)
        return quantity is not None

    def interpolate_to_av(self, av_grid: np.ndarray) -> 'PDRModelOutput':
        """
        Interpolate all quantities to a common AV grid.

        Useful for comparing codes with different spatial grids.

        Parameters
        ----------
        av_grid : np.ndarray
            Target AV grid [mag]

        Returns
        -------
        PDRModelOutput
            New instance with quantities interpolated to av_grid

        Notes
        -----
        Uses logarithmic interpolation for densities and rates.
        Linear interpolation for temperatures.
        """
        from scipy.interpolate import interp1d

        # Create new instance with interpolated data
        new_output = PDRModelOutput(
            depth=np.interp(av_grid, self.av, self.depth),
            av=av_grid.copy(),
            n_points=len(av_grid),
            av_eff=(
                np.interp(av_grid, self.av, self.av_eff)
                if self.av_eff is not None else None
            ),
            model_name=self.model_name,
            code_version=self.code_version
        )

        # Interpolate densities (log-log)
        # Use NaN outside data range (no extrapolation)
        for species, density in self.densities.items():
            if len(density) == self.n_points and np.all(density > 0):
                log_interp = interp1d(
                    self.av, np.log10(density),
                    bounds_error=False, fill_value=np.nan
                )
                new_output.densities[species] = 10**log_interp(av_grid)

        # Interpolate columns (log-log)
        # Use NaN outside data range (no extrapolation)
        for species, column in self.columns.items():
            if len(column) == self.n_points and np.all(column > 0):
                log_interp = interp1d(
                    self.av, np.log10(column),
                    bounds_error=False, fill_value=np.nan
                )
                new_output.columns[species] = 10**log_interp(av_grid)

        # Interpolate photorates (log-log)
        # Use NaN outside data range (no extrapolation)
        for rate_name, rate in self.photo_rates.items():
            if len(rate) == self.n_points and np.all(rate > 0):
                log_interp = interp1d(
                    self.av, np.log10(rate),
                    bounds_error=False, fill_value=np.nan
                )
                new_output.photo_rates[rate_name] = 10**log_interp(av_grid)

        # Interpolate heating rates (log-log for positive values)
        # Use NaN outside data range (no extrapolation)
        for process, rate in self.heating_rates.items():
            if len(rate) == self.n_points and np.all(rate > 0):
                log_interp = interp1d(
                    self.av, np.log10(rate),
                    bounds_error=False, fill_value=np.nan
                )
                new_output.heating_rates[process] = 10**log_interp(av_grid)

        # Interpolate cooling rates (absolute value for log, restore sign)
        # Use NaN outside data range (no extrapolation)
        for process, rate in self.cooling_rates.items():
            if len(rate) == self.n_points and np.all(np.abs(rate) > 0):
                sign = np.sign(rate)
                abs_rate = np.abs(rate)
                log_interp = interp1d(
                    self.av, np.log10(abs_rate),
                    bounds_error=False, fill_value=np.nan
                )
                new_output.cooling_rates[process] = sign[0] * 10**log_interp(av_grid)

        # Interpolate temperatures (linear)
        if self.gas_temperature is not None and len(self.gas_temperature) == self.n_points:
            new_output.gas_temperature = np.interp(av_grid, self.av, self.gas_temperature)

        if self.dust_temperature is not None and len(self.dust_temperature) == self.n_points:
            new_output.dust_temperature = np.interp(av_grid, self.av, self.dust_temperature)

        # Surface brightness doesn't need interpolation (single values)
        new_output.surface_brightness = self.surface_brightness.copy()

        return new_output

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"PDRModelOutput("
            f"model_name='{self.model_name}', "
            f"n_points={self.n_points}, "
            f"n_species={len(self.densities)}, "
            f"av_range=[{self.av.min():.2e}, {self.av.max():.2e}])"
        )


@dataclass
class EnsembleStats:
    """
    Statistical summary across an ensemble of PDR codes.

    Attributes
    ----------
    av : np.ndarray
        Common AV grid [mag]
    median : np.ndarray
        Median across codes
    p16 : np.ndarray
        16th percentile
    p84 : np.ndarray
        84th percentile
    n_codes : int
        Number of codes included
    quantity_name : str
        Name of quantity (e.g., 'densities.H2')
    """

    av: np.ndarray
    median: np.ndarray
    p16: np.ndarray
    p84: np.ndarray
    n_codes: int
    quantity_name: str

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"EnsembleStats("
            f"quantity='{self.quantity_name}', "
            f"n_codes={self.n_codes}, "
            f"av_range=[{self.av.min():.2e}, {self.av.max():.2e}])"
        )


@dataclass
class ComparisonMetrics:
    """
    Quantitative comparison metrics between code and benchmark ensemble.

    Attributes
    ----------
    quantity_name : str
        Quantity compared (e.g., 'densities.H2')
    mean_deviation : float
        Mean fractional deviation from ensemble median
    rms_error : float
        RMS error relative to median
    within_spread : float
        Fraction of points within 16-84 percentile spread [%]
    max_deviation_av : float
        AV where maximum deviation occurs
    max_deviation_value : float
        Value of maximum deviation
    validation_status : str
        'PASS', 'WARNING', or 'FAIL'
    """

    quantity_name: str
    mean_deviation: float
    rms_error: float
    within_spread: float
    max_deviation_av: float
    max_deviation_value: float
    validation_status: str

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"ComparisonMetrics("
            f"quantity='{self.quantity_name}', "
            f"status='{self.validation_status}', "
            f"mean_dev={self.mean_deviation:.1%}, "
            f"within_spread={self.within_spread:.1%})"
        )
