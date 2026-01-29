"""
Atom configuration data - colors, radii, and electron configurations
Based on standard chemical conventions
Now supports all 118 elements via periodic_table_data
"""

# Import full periodic table data
from config.periodic_table_data import (
    PERIODIC_TABLE, CPK_COLORS, ATOMIC_RADII as PT_ATOMIC_RADII,
    ELEMENT_CATEGORIES, get_electron_config_string
)

# Atom colors (RGB 0-1) - following CPK coloring convention
# Now includes all 118 elements
ATOM_COLORS = CPK_COLORS.copy()

# Atomic radii (relative scale for visualization, in Angstroms)
# Now includes all 118 elements  
ATOM_RADII = PT_ATOMIC_RADII.copy()

# Electron configuration for Bohr model visualization
# Format: list of electrons per shell [K, L, M, N, ...]
# Now generated from periodic table data for all 118 elements
ELECTRON_CONFIG = {symbol: data[3] for symbol, data in PERIODIC_TABLE.items()}

# Nucleus colors (usually shown as protons = red, neutrons = blue mix)
NUCLEUS_COLOR = (0.8, 0.3, 0.3)  # Reddish color for nucleus

# Electron color
ELECTRON_COLOR = (0.2, 0.5, 1.0)  # Blue color for electrons

# Electron orbital radius multipliers (distance from nucleus per shell)
ORBITAL_RADII = [0.5, 0.8, 1.1, 1.4, 1.7, 2.0, 2.3]  # K, L, M, N, O, P, Q shells

# Bond colors
BOND_COLOR = (0.6, 0.6, 0.6)  # Gray color for bonds

# Molecule definitions
# Format: {'atoms': [(element, position)], 'bonds': [(atom1_idx, atom2_idx)]}
MOLECULES = {
    'H2O': {
        'name': 'Water',
        'atoms': [
            ('O', (0.0, 0.0, 0.0)),
            ('H', (-0.76, 0.59, 0.0)),
            ('H', (0.76, 0.59, 0.0)),
        ],
        'bonds': [(0, 1), (0, 2)],
    },
    'CO2': {
        'name': 'Carbon Dioxide',
        'atoms': [
            ('C', (0.0, 0.0, 0.0)),
            ('O', (-1.16, 0.0, 0.0)),
            ('O', (1.16, 0.0, 0.0)),
        ],
        'bonds': [(0, 1), (0, 2)],  # Double bonds (shown as single for simplicity)
    },
    'CH4': {
        'name': 'Methane',
        'atoms': [
            ('C', (0.0, 0.0, 0.0)),
            ('H', (0.63, 0.63, 0.63)),
            ('H', (-0.63, -0.63, 0.63)),
            ('H', (-0.63, 0.63, -0.63)),
            ('H', (0.63, -0.63, -0.63)),
        ],
        'bonds': [(0, 1), (0, 2), (0, 3), (0, 4)],
    },
    'NH3': {
        'name': 'Ammonia',
        'atoms': [
            ('N', (0.0, 0.0, 0.0)),
            ('H', (0.94, 0.0, -0.38)),
            ('H', (-0.47, 0.81, -0.38)),
            ('H', (-0.47, -0.81, -0.38)),
        ],
        'bonds': [(0, 1), (0, 2), (0, 3)],
    },
    'O2': {
        'name': 'Oxygen',
        'atoms': [
            ('O', (-0.6, 0.0, 0.0)),
            ('O', (0.6, 0.0, 0.0)),
        ],
        'bonds': [(0, 1)],  # Double bond
    },
    'N2': {
        'name': 'Nitrogen',
        'atoms': [
            ('N', (-0.55, 0.0, 0.0)),
            ('N', (0.55, 0.0, 0.0)),
        ],
        'bonds': [(0, 1)],  # Triple bond
    },
    'H2': {
        'name': 'Hydrogen',
        'atoms': [
            ('H', (-0.37, 0.0, 0.0)),
            ('H', (0.37, 0.0, 0.0)),
        ],
        'bonds': [(0, 1)],
    },
    'HCl': {
        'name': 'Hydrogen Chloride',
        'atoms': [
            ('H', (-0.64, 0.0, 0.0)),
            ('Cl', (0.64, 0.0, 0.0)),
        ],
        'bonds': [(0, 1)],
    },
    'NaCl': {
        'name': 'Sodium Chloride',
        'atoms': [
            ('Na', (-1.2, 0.0, 0.0)),
            ('Cl', (1.2, 0.0, 0.0)),
        ],
        'bonds': [(0, 1)],  # Ionic bond
    },
    'H2S': {
        'name': 'Hydrogen Sulfide',
        'atoms': [
            ('S', (0.0, 0.0, 0.0)),
            ('H', (-0.97, 0.54, 0.0)),
            ('H', (0.97, 0.54, 0.0)),
        ],
        'bonds': [(0, 1), (0, 2)],
    },
    'SO2': {
        'name': 'Sulfur Dioxide',
        'atoms': [
            ('S', (0.0, 0.0, 0.0)),
            ('O', (-1.2, 0.7, 0.0)),
            ('O', (1.2, 0.7, 0.0)),
        ],
        'bonds': [(0, 1), (0, 2)],
    },
    'NO2': {
        'name': 'Nitrogen Dioxide',
        'atoms': [
            ('N', (0.0, 0.0, 0.0)),
            ('O', (-1.1, 0.5, 0.0)),
            ('O', (1.1, 0.5, 0.0)),
        ],
        'bonds': [(0, 1), (0, 2)],
    },
    'C2H6': {
        'name': 'Ethane',
        'atoms': [
            ('C', (-0.77, 0.0, 0.0)),
            ('C', (0.77, 0.0, 0.0)),
            ('H', (-1.16, 0.63, 0.63)),
            ('H', (-1.16, 0.63, -0.63)),
            ('H', (-1.16, -0.89, 0.0)),
            ('H', (1.16, -0.63, 0.63)),
            ('H', (1.16, -0.63, -0.63)),
            ('H', (1.16, 0.89, 0.0)),
        ],
        'bonds': [(0, 1), (0, 2), (0, 3), (0, 4), (1, 5), (1, 6), (1, 7)],
    },
    'C2H4': {
        'name': 'Ethylene',
        'atoms': [
            ('C', (-0.67, 0.0, 0.0)),
            ('C', (0.67, 0.0, 0.0)),
            ('H', (-1.24, 0.93, 0.0)),
            ('H', (-1.24, -0.93, 0.0)),
            ('H', (1.24, 0.93, 0.0)),
            ('H', (1.24, -0.93, 0.0)),
        ],
        'bonds': [(0, 1), (0, 2), (0, 3), (1, 4), (1, 5)],  # C=C double bond
    },
    'C2H2': {
        'name': 'Acetylene',
        'atoms': [
            ('C', (-0.6, 0.0, 0.0)),
            ('C', (0.6, 0.0, 0.0)),
            ('H', (-1.66, 0.0, 0.0)),
            ('H', (1.66, 0.0, 0.0)),
        ],
        'bonds': [(0, 1), (0, 2), (1, 3)],  # C≡C triple bond
    },
    'CH3OH': {
        'name': 'Methanol',
        'atoms': [
            ('C', (0.0, 0.0, 0.0)),
            ('O', (1.43, 0.0, 0.0)),
            ('H', (1.83, 0.89, 0.0)),
            ('H', (-0.39, 0.63, 0.63)),
            ('H', (-0.39, 0.63, -0.63)),
            ('H', (-0.39, -0.89, 0.0)),
        ],
        'bonds': [(0, 1), (1, 2), (0, 3), (0, 4), (0, 5)],
    },
    'HCHO': {
        'name': 'Formaldehyde',
        'atoms': [
            ('C', (0.0, 0.0, 0.0)),
            ('O', (0.0, 1.21, 0.0)),
            ('H', (-0.94, -0.54, 0.0)),
            ('H', (0.94, -0.54, 0.0)),
        ],
        'bonds': [(0, 1), (0, 2), (0, 3)],  # C=O double bond
    },
    'HCN': {
        'name': 'Hydrogen Cyanide',
        'atoms': [
            ('H', (-1.63, 0.0, 0.0)),
            ('C', (-0.56, 0.0, 0.0)),
            ('N', (0.6, 0.0, 0.0)),
        ],
        'bonds': [(0, 1), (1, 2)],  # C≡N triple bond
    },
    'H2O2': {
        'name': 'Hydrogen Peroxide',
        'atoms': [
            ('O', (-0.7, 0.0, 0.2)),
            ('O', (0.7, 0.0, -0.2)),
            ('H', (-1.0, 0.8, -0.2)),
            ('H', (1.0, -0.8, 0.2)),
        ],
        'bonds': [(0, 1), (0, 2), (1, 3)],
    },
    'C6H6': {
        'name': 'Benzene',
        'atoms': [
            ('C', (1.4, 0.0, 0.0)),
            ('C', (0.7, 1.21, 0.0)),
            ('C', (-0.7, 1.21, 0.0)),
            ('C', (-1.4, 0.0, 0.0)),
            ('C', (-0.7, -1.21, 0.0)),
            ('C', (0.7, -1.21, 0.0)),
            ('H', (2.49, 0.0, 0.0)),
            ('H', (1.24, 2.15, 0.0)),
            ('H', (-1.24, 2.15, 0.0)),
            ('H', (-2.49, 0.0, 0.0)),
            ('H', (-1.24, -2.15, 0.0)),
            ('H', (1.24, -2.15, 0.0)),
        ],
        'bonds': [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0),
                  (0, 6), (1, 7), (2, 8), (3, 9), (4, 10), (5, 11)],
    },
    'CCl4': {
        'name': 'Carbon Tetrachloride',
        'atoms': [
            ('C', (0.0, 0.0, 0.0)),
            ('Cl', (0.9, 0.9, 0.9)),
            ('Cl', (-0.9, -0.9, 0.9)),
            ('Cl', (-0.9, 0.9, -0.9)),
            ('Cl', (0.9, -0.9, -0.9)),
        ],
        'bonds': [(0, 1), (0, 2), (0, 3), (0, 4)],
    },
    'SF6': {
        'name': 'Sulfur Hexafluoride',
        'atoms': [
            ('S', (0.0, 0.0, 0.0)),
            ('F', (1.56, 0.0, 0.0)),
            ('F', (-1.56, 0.0, 0.0)),
            ('F', (0.0, 1.56, 0.0)),
            ('F', (0.0, -1.56, 0.0)),
            ('F', (0.0, 0.0, 1.56)),
            ('F', (0.0, 0.0, -1.56)),
        ],
        'bonds': [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6)],
    },
    'PH3': {
        'name': 'Phosphine',
        'atoms': [
            ('P', (0.0, 0.0, 0.0)),
            ('H', (0.96, 0.0, -0.59)),
            ('H', (-0.48, 0.83, -0.59)),
            ('H', (-0.48, -0.83, -0.59)),
        ],
        'bonds': [(0, 1), (0, 2), (0, 3)],
    },
    'SiH4': {
        'name': 'Silane',
        'atoms': [
            ('Si', (0.0, 0.0, 0.0)),
            ('H', (0.86, 0.86, 0.86)),
            ('H', (-0.86, -0.86, 0.86)),
            ('H', (-0.86, 0.86, -0.86)),
            ('H', (0.86, -0.86, -0.86)),
        ],
        'bonds': [(0, 1), (0, 2), (0, 3), (0, 4)],
    },
    'CO': {
        'name': 'Carbon Monoxide',
        'atoms': [
            ('C', (-0.56, 0.0, 0.0)),
            ('O', (0.56, 0.0, 0.0)),
        ],
        'bonds': [(0, 1)],  # Triple bond
    },
    'NO': {
        'name': 'Nitric Oxide',
        'atoms': [
            ('N', (-0.58, 0.0, 0.0)),
            ('O', (0.58, 0.0, 0.0)),
        ],
        'bonds': [(0, 1)],
    },
    'O3': {
        'name': 'Ozone',
        'atoms': [
            ('O', (0.0, 0.0, 0.0)),
            ('O', (-1.08, 0.7, 0.0)),
            ('O', (1.08, 0.7, 0.0)),
        ],
        'bonds': [(0, 1), (0, 2)],
    },
    'HF': {
        'name': 'Hydrogen Fluoride',
        'atoms': [
            ('H', (-0.46, 0.0, 0.0)),
            ('F', (0.46, 0.0, 0.0)),
        ],
        'bonds': [(0, 1)],
    },
    'HBr': {
        'name': 'Hydrogen Bromide',
        'atoms': [
            ('H', (-0.71, 0.0, 0.0)),
            ('Br', (0.71, 0.0, 0.0)),
        ],
        'bonds': [(0, 1)],
    },
    'Cl2': {
        'name': 'Chlorine',
        'atoms': [
            ('Cl', (-0.99, 0.0, 0.0)),
            ('Cl', (0.99, 0.0, 0.0)),
        ],
        'bonds': [(0, 1)],
    },
    'F2': {
        'name': 'Fluorine',
        'atoms': [
            ('F', (-0.71, 0.0, 0.0)),
            ('F', (0.71, 0.0, 0.0)),
        ],
        'bonds': [(0, 1)],
    },
    'CH3Cl': {
        'name': 'Chloromethane',
        'atoms': [
            ('C', (0.0, 0.0, 0.0)),
            ('Cl', (1.78, 0.0, 0.0)),
            ('H', (-0.39, 0.63, 0.63)),
            ('H', (-0.39, 0.63, -0.63)),
            ('H', (-0.39, -0.89, 0.0)),
        ],
        'bonds': [(0, 1), (0, 2), (0, 3), (0, 4)],
    },
}
