"""
Complete Periodic Table Data for 118 Elements
Includes: Symbol, Name (Vietnamese), Atomic Number, Mass, Electron Configuration, 
          Position in table (row, col), Category/Color group
"""

# Element categories with colors (following standard periodic table coloring)
ELEMENT_CATEGORIES = {
    'alkali_metal': '#FF6666',           # Đỏ - Kim loại kiềm
    'alkaline_earth': '#FFDEAD',         # Cam nhạt - Kim loại kiềm thổ  
    'transition_metal': '#FFC0C0',       # Hồng - Kim loại chuyển tiếp
    'post_transition': '#CCCCCC',        # Xám - Kim loại sau chuyển tiếp
    'metalloid': '#CCCC99',              # Vàng xanh - Á kim
    'nonmetal': '#A0FFA0',               # Xanh lá - Phi kim
    'halogen': '#FFFF99',                # Vàng - Halogen
    'noble_gas': '#C0FFFF',              # Cyan - Khí hiếm
    'lanthanide': '#FFBFFF',             # Hồng tím - Lanthanide
    'actinide': '#FF99CC',               # Hồng đậm - Actinide
    'unknown': '#E8E8E8',                # Xám nhạt - Chưa xác định
}

# Number of neutrons for each element (most common isotope)
# Format: Symbol: number_of_neutrons
NEUTRON_COUNT = {
    'H': 0, 'He': 2,
    'Li': 4, 'Be': 5, 'B': 6, 'C': 6, 'N': 7, 'O': 8, 'F': 10, 'Ne': 10,
    'Na': 12, 'Mg': 12, 'Al': 14, 'Si': 14, 'P': 16, 'S': 16, 'Cl': 18, 'Ar': 22,
    'K': 20, 'Ca': 20, 'Sc': 24, 'Ti': 26, 'V': 28, 'Cr': 28, 'Mn': 30, 'Fe': 30,
    'Co': 32, 'Ni': 30, 'Cu': 34, 'Zn': 34, 'Ga': 38, 'Ge': 42, 'As': 42, 'Se': 46,
    'Br': 44, 'Kr': 48, 'Rb': 48, 'Sr': 50, 'Y': 50, 'Zr': 52, 'Nb': 52, 'Mo': 56,
    'Tc': 55, 'Ru': 58, 'Rh': 58, 'Pd': 60, 'Ag': 60, 'Cd': 66, 'In': 66, 'Sn': 70,
    'Sb': 70, 'Te': 78, 'I': 74, 'Xe': 78, 'Cs': 78, 'Ba': 82, 'La': 82, 'Ce': 82,
    'Pr': 82, 'Nd': 84, 'Pm': 84, 'Sm': 90, 'Eu': 90, 'Gd': 94, 'Tb': 94, 'Dy': 98,
    'Ho': 98, 'Er': 100, 'Tm': 100, 'Yb': 104, 'Lu': 104, 'Hf': 108, 'Ta': 108,
    'W': 110, 'Re': 112, 'Os': 116, 'Ir': 116, 'Pt': 118, 'Au': 118, 'Hg': 122,
    'Tl': 124, 'Pb': 126, 'Bi': 126, 'Po': 126, 'At': 126, 'Rn': 136, 'Fr': 136,
    'Ra': 138, 'Ac': 138, 'Th': 142, 'Pa': 140, 'U': 146, 'Np': 144, 'Pu': 150,
    'Am': 148, 'Cm': 151, 'Bk': 150, 'Cf': 153, 'Es': 153, 'Fm': 157, 'Md': 157,
    'No': 157, 'Lr': 159, 'Rf': 163, 'Db': 163, 'Sg': 163, 'Bh': 163, 'Hs': 169,
    'Mt': 169, 'Ds': 171, 'Rg': 171, 'Cn': 173, 'Nh': 173, 'Fl': 175, 'Mc': 175,
    'Lv': 177, 'Ts': 177, 'Og': 176,
}

# Isotope data for common elements
# Format: Symbol: [(mass_number, neutrons, name, abundance%), ...]
# mass_number = protons + neutrons
ISOTOPES = {
    'H': [
        (1, 0, 'Protium (¹H)', 99.98),
        (2, 1, 'Deuterium (²H/D)', 0.02),
        (3, 2, 'Tritium (³H/T)', 0.0),  # Radioactive
    ],
    'He': [
        (3, 1, 'Helium-3 (³He)', 0.0002),
        (4, 2, 'Helium-4 (⁴He)', 99.9998),
    ],
    'Li': [
        (6, 3, 'Lithium-6 (⁶Li)', 7.5),
        (7, 4, 'Lithium-7 (⁷Li)', 92.5),
    ],
    'Be': [
        (9, 5, 'Beryllium-9 (⁹Be)', 100.0),
    ],
    'B': [
        (10, 5, 'Boron-10 (¹⁰B)', 19.9),
        (11, 6, 'Boron-11 (¹¹B)', 80.1),
    ],
    'C': [
        (12, 6, 'Carbon-12 (¹²C)', 98.9),
        (13, 7, 'Carbon-13 (¹³C)', 1.1),
        (14, 8, 'Carbon-14 (¹⁴C)', 0.0),  # Radioactive
    ],
    'N': [
        (14, 7, 'Nitrogen-14 (¹⁴N)', 99.6),
        (15, 8, 'Nitrogen-15 (¹⁵N)', 0.4),
    ],
    'O': [
        (16, 8, 'Oxygen-16 (¹⁶O)', 99.76),
        (17, 9, 'Oxygen-17 (¹⁷O)', 0.04),
        (18, 10, 'Oxygen-18 (¹⁸O)', 0.20),
    ],
    'F': [
        (19, 10, 'Fluorine-19 (¹⁹F)', 100.0),
    ],
    'Ne': [
        (20, 10, 'Neon-20 (²⁰Ne)', 90.48),
        (21, 11, 'Neon-21 (²¹Ne)', 0.27),
        (22, 12, 'Neon-22 (²²Ne)', 9.25),
    ],
    'Na': [
        (23, 12, 'Sodium-23 (²³Na)', 100.0),
    ],
    'Mg': [
        (24, 12, 'Magnesium-24 (²⁴Mg)', 78.99),
        (25, 13, 'Magnesium-25 (²⁵Mg)', 10.00),
        (26, 14, 'Magnesium-26 (²⁶Mg)', 11.01),
    ],
    'Al': [
        (27, 14, 'Aluminum-27 (²⁷Al)', 100.0),
    ],
    'Si': [
        (28, 14, 'Silicon-28 (²⁸Si)', 92.23),
        (29, 15, 'Silicon-29 (²⁹Si)', 4.67),
        (30, 16, 'Silicon-30 (³⁰Si)', 3.10),
    ],
    'P': [
        (31, 16, 'Phosphorus-31 (³¹P)', 100.0),
    ],
    'S': [
        (32, 16, 'Sulfur-32 (³²S)', 94.93),
        (33, 17, 'Sulfur-33 (³³S)', 0.76),
        (34, 18, 'Sulfur-34 (³⁴S)', 4.29),
        (36, 20, 'Sulfur-36 (³⁶S)', 0.02),
    ],
    'Cl': [
        (35, 18, 'Chlorine-35 (³⁵Cl)', 75.78),
        (37, 20, 'Chlorine-37 (³⁷Cl)', 24.22),
    ],
    'Ar': [
        (36, 18, 'Argon-36 (³⁶Ar)', 0.3365),
        (38, 20, 'Argon-38 (³⁸Ar)', 0.0632),
        (40, 22, 'Argon-40 (⁴⁰Ar)', 99.6003),
    ],
    'K': [
        (39, 20, 'Potassium-39 (³⁹K)', 93.26),
        (40, 21, 'Potassium-40 (⁴⁰K)', 0.01),  # Radioactive
        (41, 22, 'Potassium-41 (⁴¹K)', 6.73),
    ],
    'Ca': [
        (40, 20, 'Calcium-40 (⁴⁰Ca)', 96.94),
        (42, 22, 'Calcium-42 (⁴²Ca)', 0.65),
        (43, 23, 'Calcium-43 (⁴³Ca)', 0.14),
        (44, 24, 'Calcium-44 (⁴⁴Ca)', 2.09),
        (48, 28, 'Calcium-48 (⁴⁸Ca)', 0.19),
    ],
    'Fe': [
        (54, 28, 'Iron-54 (⁵⁴Fe)', 5.85),
        (56, 30, 'Iron-56 (⁵⁶Fe)', 91.75),
        (57, 31, 'Iron-57 (⁵⁷Fe)', 2.12),
        (58, 32, 'Iron-58 (⁵⁸Fe)', 0.28),
    ],
    'Cu': [
        (63, 34, 'Copper-63 (⁶³Cu)', 69.17),
        (65, 36, 'Copper-65 (⁶⁵Cu)', 30.83),
    ],
    'Zn': [
        (64, 34, 'Zinc-64 (⁶⁴Zn)', 48.63),
        (66, 36, 'Zinc-66 (⁶⁶Zn)', 27.90),
        (67, 37, 'Zinc-67 (⁶⁷Zn)', 4.10),
        (68, 38, 'Zinc-68 (⁶⁸Zn)', 18.75),
        (70, 40, 'Zinc-70 (⁷⁰Zn)', 0.62),
    ],
    'Br': [
        (79, 44, 'Bromine-79 (⁷⁹Br)', 50.69),
        (81, 46, 'Bromine-81 (⁸¹Br)', 49.31),
    ],
    'Kr': [
        (78, 42, 'Krypton-78 (⁷⁸Kr)', 0.35),
        (80, 44, 'Krypton-80 (⁸⁰Kr)', 2.28),
        (82, 46, 'Krypton-82 (⁸²Kr)', 11.58),
        (83, 47, 'Krypton-83 (⁸³Kr)', 11.49),
        (84, 48, 'Krypton-84 (⁸⁴Kr)', 57.00),
        (86, 50, 'Krypton-86 (⁸⁶Kr)', 17.30),
    ],
    'Ag': [
        (107, 60, 'Silver-107 (¹⁰⁷Ag)', 51.84),
        (109, 62, 'Silver-109 (¹⁰⁹Ag)', 48.16),
    ],
    'I': [
        (127, 74, 'Iodine-127 (¹²⁷I)', 100.0),
    ],
    'Xe': [
        (124, 70, 'Xenon-124 (¹²⁴Xe)', 0.09),
        (126, 72, 'Xenon-126 (¹²⁶Xe)', 0.09),
        (128, 74, 'Xenon-128 (¹²⁸Xe)', 1.92),
        (129, 75, 'Xenon-129 (¹²⁹Xe)', 26.44),
        (130, 76, 'Xenon-130 (¹³⁰Xe)', 4.08),
        (131, 77, 'Xenon-131 (¹³¹Xe)', 21.18),
        (132, 78, 'Xenon-132 (¹³²Xe)', 26.89),
        (134, 80, 'Xenon-134 (¹³⁴Xe)', 10.44),
        (136, 82, 'Xenon-136 (¹³⁶Xe)', 8.87),
    ],
    'Au': [
        (197, 118, 'Gold-197 (¹⁹⁷Au)', 100.0),
    ],
    'Pb': [
        (204, 122, 'Lead-204 (²⁰⁴Pb)', 1.4),
        (206, 124, 'Lead-206 (²⁰⁶Pb)', 24.1),
        (207, 125, 'Lead-207 (²⁰⁷Pb)', 22.1),
        (208, 126, 'Lead-208 (²⁰⁸Pb)', 52.4),
    ],
    'U': [
        (234, 142, 'Uranium-234 (²³⁴U)', 0.0055),
        (235, 143, 'Uranium-235 (²³⁵U)', 0.72),  # Fissile
        (238, 146, 'Uranium-238 (²³⁸U)', 99.27),
    ],
}

# Helper function to get isotopes for an element
def get_isotopes(symbol):
    """Get list of isotopes for an element. Returns list of (mass_number, neutrons, name, abundance)"""
    return ISOTOPES.get(symbol, [(PERIODIC_TABLE[symbol][0] + NEUTRON_COUNT.get(symbol, 0), 
                                   NEUTRON_COUNT.get(symbol, 0), 
                                   f'{symbol}-{PERIODIC_TABLE[symbol][0] + NEUTRON_COUNT.get(symbol, 0)}',
                                   100.0)])

# Helper function to get default neutron count (most abundant isotope)
def get_default_neutrons(symbol):
    """Get the neutron count of the most abundant isotope"""
    if symbol in ISOTOPES:
        # Find the most abundant isotope
        isotopes = ISOTOPES[symbol]
        most_abundant = max(isotopes, key=lambda x: x[3])
        return most_abundant[1]
    return NEUTRON_COUNT.get(symbol, 0)

# Complete periodic table data
# Format: Symbol: (Atomic Number, Vietnamese Name, Mass, [Electron Config], Category, Row, Col)
PERIODIC_TABLE = {
    # Period 1
    'H':  (1, 'Hiđro', 1.008, [1], 'nonmetal', 1, 1),
    'He': (2, 'Heli', 4.003, [2], 'noble_gas', 1, 18),
    
    # Period 2
    'Li': (3, 'Liti', 6.94, [2, 1], 'alkali_metal', 2, 1),
    'Be': (4, 'Beri', 9.012, [2, 2], 'alkaline_earth', 2, 2),
    'B':  (5, 'Bo', 10.81, [2, 3], 'metalloid', 2, 13),
    'C':  (6, 'Cacbon', 12.01, [2, 4], 'nonmetal', 2, 14),
    'N':  (7, 'Nitơ', 14.01, [2, 5], 'nonmetal', 2, 15),
    'O':  (8, 'Oxi', 16.00, [2, 6], 'nonmetal', 2, 16),
    'F':  (9, 'Flo', 19.00, [2, 7], 'halogen', 2, 17),
    'Ne': (10, 'Neon', 20.18, [2, 8], 'noble_gas', 2, 18),
    
    # Period 3
    'Na': (11, 'Natri', 22.99, [2, 8, 1], 'alkali_metal', 3, 1),
    'Mg': (12, 'Magiê', 24.31, [2, 8, 2], 'alkaline_earth', 3, 2),
    'Al': (13, 'Nhôm', 26.98, [2, 8, 3], 'post_transition', 3, 13),
    'Si': (14, 'Silic', 28.09, [2, 8, 4], 'metalloid', 3, 14),
    'P':  (15, 'Photpho', 30.97, [2, 8, 5], 'nonmetal', 3, 15),
    'S':  (16, 'Lưu huỳnh', 32.07, [2, 8, 6], 'nonmetal', 3, 16),
    'Cl': (17, 'Clo', 35.45, [2, 8, 7], 'halogen', 3, 17),
    'Ar': (18, 'Argon', 39.95, [2, 8, 8], 'noble_gas', 3, 18),
    
    # Period 4
    'K':  (19, 'Kali', 39.10, [2, 8, 8, 1], 'alkali_metal', 4, 1),
    'Ca': (20, 'Canxi', 40.08, [2, 8, 8, 2], 'alkaline_earth', 4, 2),
    'Sc': (21, 'Scandi', 44.96, [2, 8, 9, 2], 'transition_metal', 4, 3),
    'Ti': (22, 'Titan', 47.87, [2, 8, 10, 2], 'transition_metal', 4, 4),
    'V':  (23, 'Vanadi', 50.94, [2, 8, 11, 2], 'transition_metal', 4, 5),
    'Cr': (24, 'Crom', 52.00, [2, 8, 13, 1], 'transition_metal', 4, 6),
    'Mn': (25, 'Mangan', 54.94, [2, 8, 13, 2], 'transition_metal', 4, 7),
    'Fe': (26, 'Sắt', 55.85, [2, 8, 14, 2], 'transition_metal', 4, 8),
    'Co': (27, 'Coban', 58.93, [2, 8, 15, 2], 'transition_metal', 4, 9),
    'Ni': (28, 'Niken', 58.69, [2, 8, 16, 2], 'transition_metal', 4, 10),
    'Cu': (29, 'Đồng', 63.55, [2, 8, 18, 1], 'transition_metal', 4, 11),
    'Zn': (30, 'Kẽm', 65.38, [2, 8, 18, 2], 'transition_metal', 4, 12),
    'Ga': (31, 'Gali', 69.72, [2, 8, 18, 3], 'post_transition', 4, 13),
    'Ge': (32, 'Gecmani', 72.63, [2, 8, 18, 4], 'metalloid', 4, 14),
    'As': (33, 'Asen', 74.92, [2, 8, 18, 5], 'metalloid', 4, 15),
    'Se': (34, 'Selen', 78.97, [2, 8, 18, 6], 'nonmetal', 4, 16),
    'Br': (35, 'Brom', 79.90, [2, 8, 18, 7], 'halogen', 4, 17),
    'Kr': (36, 'Kripton', 83.80, [2, 8, 18, 8], 'noble_gas', 4, 18),
    
    # Period 5
    'Rb': (37, 'Rubidi', 85.47, [2, 8, 18, 8, 1], 'alkali_metal', 5, 1),
    'Sr': (38, 'Stronti', 87.62, [2, 8, 18, 8, 2], 'alkaline_earth', 5, 2),
    'Y':  (39, 'Ytri', 88.91, [2, 8, 18, 9, 2], 'transition_metal', 5, 3),
    'Zr': (40, 'Zirconi', 91.22, [2, 8, 18, 10, 2], 'transition_metal', 5, 4),
    'Nb': (41, 'Niobi', 92.91, [2, 8, 18, 12, 1], 'transition_metal', 5, 5),
    'Mo': (42, 'Molipđen', 95.95, [2, 8, 18, 13, 1], 'transition_metal', 5, 6),
    'Tc': (43, 'Tecneti', 98, [2, 8, 18, 13, 2], 'transition_metal', 5, 7),
    'Ru': (44, 'Ruteni', 101.1, [2, 8, 18, 15, 1], 'transition_metal', 5, 8),
    'Rh': (45, 'Rođi', 102.9, [2, 8, 18, 16, 1], 'transition_metal', 5, 9),
    'Pd': (46, 'Paladi', 106.4, [2, 8, 18, 18, 0], 'transition_metal', 5, 10),
    'Ag': (47, 'Bạc', 107.9, [2, 8, 18, 18, 1], 'transition_metal', 5, 11),
    'Cd': (48, 'Cadimi', 112.4, [2, 8, 18, 18, 2], 'transition_metal', 5, 12),
    'In': (49, 'Indi', 114.8, [2, 8, 18, 18, 3], 'post_transition', 5, 13),
    'Sn': (50, 'Thiếc', 118.7, [2, 8, 18, 18, 4], 'post_transition', 5, 14),
    'Sb': (51, 'Antimon', 121.8, [2, 8, 18, 18, 5], 'metalloid', 5, 15),
    'Te': (52, 'Telua', 127.6, [2, 8, 18, 18, 6], 'metalloid', 5, 16),
    'I':  (53, 'Iot', 126.9, [2, 8, 18, 18, 7], 'halogen', 5, 17),
    'Xe': (54, 'Xenon', 131.3, [2, 8, 18, 18, 8], 'noble_gas', 5, 18),
    
    # Period 6
    'Cs': (55, 'Xesi', 132.9, [2, 8, 18, 18, 8, 1], 'alkali_metal', 6, 1),
    'Ba': (56, 'Bari', 137.3, [2, 8, 18, 18, 8, 2], 'alkaline_earth', 6, 2),
    # Lanthanides (La-Lu) - Row 6, Col 3 points to them
    'La': (57, 'Lantan', 138.9, [2, 8, 18, 18, 9, 2], 'lanthanide', 9, 3),
    'Ce': (58, 'Xeri', 140.1, [2, 8, 18, 19, 9, 2], 'lanthanide', 9, 4),
    'Pr': (59, 'Prazeođim', 140.9, [2, 8, 18, 21, 8, 2], 'lanthanide', 9, 5),
    'Nd': (60, 'Neođim', 144.2, [2, 8, 18, 22, 8, 2], 'lanthanide', 9, 6),
    'Pm': (61, 'Prometi', 145, [2, 8, 18, 23, 8, 2], 'lanthanide', 9, 7),
    'Sm': (62, 'Samari', 150.4, [2, 8, 18, 24, 8, 2], 'lanthanide', 9, 8),
    'Eu': (63, 'Europi', 152.0, [2, 8, 18, 25, 8, 2], 'lanthanide', 9, 9),
    'Gd': (64, 'Gađolini', 157.3, [2, 8, 18, 25, 9, 2], 'lanthanide', 9, 10),
    'Tb': (65, 'Tecbi', 158.9, [2, 8, 18, 27, 8, 2], 'lanthanide', 9, 11),
    'Dy': (66, 'Đysprozi', 162.5, [2, 8, 18, 28, 8, 2], 'lanthanide', 9, 12),
    'Ho': (67, 'Honmi', 164.9, [2, 8, 18, 29, 8, 2], 'lanthanide', 9, 13),
    'Er': (68, 'Erbi', 167.3, [2, 8, 18, 30, 8, 2], 'lanthanide', 9, 14),
    'Tm': (69, 'Tuli', 168.9, [2, 8, 18, 31, 8, 2], 'lanthanide', 9, 15),
    'Yb': (70, 'Ytecbi', 173.0, [2, 8, 18, 32, 8, 2], 'lanthanide', 9, 16),
    'Lu': (71, 'Lutexi', 175.0, [2, 8, 18, 32, 9, 2], 'lanthanide', 9, 17),
    # Continue Period 6
    'Hf': (72, 'Hafini', 178.5, [2, 8, 18, 32, 10, 2], 'transition_metal', 6, 4),
    'Ta': (73, 'Tantan', 180.9, [2, 8, 18, 32, 11, 2], 'transition_metal', 6, 5),
    'W':  (74, 'Vonfam', 183.8, [2, 8, 18, 32, 12, 2], 'transition_metal', 6, 6),
    'Re': (75, 'Reni', 186.2, [2, 8, 18, 32, 13, 2], 'transition_metal', 6, 7),
    'Os': (76, 'Osmi', 190.2, [2, 8, 18, 32, 14, 2], 'transition_metal', 6, 8),
    'Ir': (77, 'Iriđi', 192.2, [2, 8, 18, 32, 15, 2], 'transition_metal', 6, 9),
    'Pt': (78, 'Platin', 195.1, [2, 8, 18, 32, 17, 1], 'transition_metal', 6, 10),
    'Au': (79, 'Vàng', 197.0, [2, 8, 18, 32, 18, 1], 'transition_metal', 6, 11),
    'Hg': (80, 'Thủy ngân', 200.6, [2, 8, 18, 32, 18, 2], 'transition_metal', 6, 12),
    'Tl': (81, 'Tali', 204.4, [2, 8, 18, 32, 18, 3], 'post_transition', 6, 13),
    'Pb': (82, 'Chì', 207.2, [2, 8, 18, 32, 18, 4], 'post_transition', 6, 14),
    'Bi': (83, 'Bitmut', 209.0, [2, 8, 18, 32, 18, 5], 'post_transition', 6, 15),
    'Po': (84, 'Poloni', 209, [2, 8, 18, 32, 18, 6], 'metalloid', 6, 16),
    'At': (85, 'Atatin', 210, [2, 8, 18, 32, 18, 7], 'halogen', 6, 17),
    'Rn': (86, 'Radon', 222, [2, 8, 18, 32, 18, 8], 'noble_gas', 6, 18),
    
    # Period 7
    'Fr': (87, 'Franxi', 223, [2, 8, 18, 32, 18, 8, 1], 'alkali_metal', 7, 1),
    'Ra': (88, 'Rađi', 226, [2, 8, 18, 32, 18, 8, 2], 'alkaline_earth', 7, 2),
    # Actinides (Ac-Lr) - Row 7, Col 3 points to them
    'Ac': (89, 'Actini', 227, [2, 8, 18, 32, 18, 9, 2], 'actinide', 10, 3),
    'Th': (90, 'Thori', 232.0, [2, 8, 18, 32, 18, 10, 2], 'actinide', 10, 4),
    'Pa': (91, 'Protactini', 231.0, [2, 8, 18, 32, 20, 9, 2], 'actinide', 10, 5),
    'U':  (92, 'Urani', 238.0, [2, 8, 18, 32, 21, 9, 2], 'actinide', 10, 6),
    'Np': (93, 'Neptuni', 237, [2, 8, 18, 32, 22, 9, 2], 'actinide', 10, 7),
    'Pu': (94, 'Plutoni', 244, [2, 8, 18, 32, 24, 8, 2], 'actinide', 10, 8),
    'Am': (95, 'Americi', 243, [2, 8, 18, 32, 25, 8, 2], 'actinide', 10, 9),
    'Cm': (96, 'Curi', 247, [2, 8, 18, 32, 25, 9, 2], 'actinide', 10, 10),
    'Bk': (97, 'Beckeli', 247, [2, 8, 18, 32, 27, 8, 2], 'actinide', 10, 11),
    'Cf': (98, 'Californi', 251, [2, 8, 18, 32, 28, 8, 2], 'actinide', 10, 12),
    'Es': (99, 'Ensteni', 252, [2, 8, 18, 32, 29, 8, 2], 'actinide', 10, 13),
    'Fm': (100, 'Fecmi', 257, [2, 8, 18, 32, 30, 8, 2], 'actinide', 10, 14),
    'Md': (101, 'Menđelevi', 258, [2, 8, 18, 32, 31, 8, 2], 'actinide', 10, 15),
    'No': (102, 'Nobeli', 259, [2, 8, 18, 32, 32, 8, 2], 'actinide', 10, 16),
    'Lr': (103, 'Lorenxi', 262, [2, 8, 18, 32, 32, 8, 3], 'actinide', 10, 17),
    # Continue Period 7
    'Rf': (104, 'Rutherfordi', 267, [2, 8, 18, 32, 32, 10, 2], 'transition_metal', 7, 4),
    'Db': (105, 'Dubni', 268, [2, 8, 18, 32, 32, 11, 2], 'transition_metal', 7, 5),
    'Sg': (106, 'Siborgi', 269, [2, 8, 18, 32, 32, 12, 2], 'transition_metal', 7, 6),
    'Bh': (107, 'Bohri', 270, [2, 8, 18, 32, 32, 13, 2], 'transition_metal', 7, 7),
    'Hs': (108, 'Hassi', 277, [2, 8, 18, 32, 32, 14, 2], 'transition_metal', 7, 8),
    'Mt': (109, 'Meitneri', 278, [2, 8, 18, 32, 32, 15, 2], 'unknown', 7, 9),
    'Ds': (110, 'Darmstadti', 281, [2, 8, 18, 32, 32, 16, 2], 'unknown', 7, 10),
    'Rg': (111, 'Roentgeni', 282, [2, 8, 18, 32, 32, 17, 2], 'unknown', 7, 11),
    'Cn': (112, 'Copernixi', 285, [2, 8, 18, 32, 32, 18, 2], 'transition_metal', 7, 12),
    'Nh': (113, 'Nihoni', 286, [2, 8, 18, 32, 32, 18, 3], 'unknown', 7, 13),
    'Fl': (114, 'Flerovi', 289, [2, 8, 18, 32, 32, 18, 4], 'unknown', 7, 14),
    'Mc': (115, 'Moscovi', 290, [2, 8, 18, 32, 32, 18, 5], 'unknown', 7, 15),
    'Lv': (116, 'Livermori', 293, [2, 8, 18, 32, 32, 18, 6], 'unknown', 7, 16),
    'Ts': (117, 'Tennessine', 294, [2, 8, 18, 32, 32, 18, 7], 'halogen', 7, 17),
    'Og': (118, 'Oganesson', 294, [2, 8, 18, 32, 32, 18, 8], 'noble_gas', 7, 18),
}

# CPK colors for 3D visualization (RGB 0-1)
CPK_COLORS = {
    'H': (1.0, 1.0, 1.0),       # White
    'He': (0.85, 1.0, 1.0),     # Light cyan
    'Li': (0.8, 0.5, 1.0),      # Violet
    'Be': (0.76, 1.0, 0.0),     # Dark green
    'B': (1.0, 0.71, 0.71),     # Salmon
    'C': (0.2, 0.2, 0.2),       # Dark gray/Black
    'N': (0.05, 0.05, 1.0),     # Blue
    'O': (1.0, 0.05, 0.05),     # Red
    'F': (0.56, 0.88, 0.31),    # Light green
    'Ne': (0.7, 0.89, 0.96),    # Cyan
    'Na': (0.67, 0.36, 0.95),   # Purple
    'Mg': (0.54, 1.0, 0.0),     # Green
    'Al': (0.75, 0.65, 0.65),   # Light gray
    'Si': (0.94, 0.78, 0.63),   # Tan
    'P': (1.0, 0.5, 0.0),       # Orange
    'S': (1.0, 1.0, 0.19),      # Yellow
    'Cl': (0.12, 0.94, 0.12),   # Green
    'Ar': (0.5, 0.82, 0.89),    # Cyan
    'K': (0.56, 0.25, 0.83),    # Purple
    'Ca': (0.24, 1.0, 0.0),     # Green
    'Sc': (0.9, 0.9, 0.9),      # Light gray
    'Ti': (0.75, 0.76, 0.78),   # Gray
    'V': (0.65, 0.65, 0.67),    # Gray
    'Cr': (0.54, 0.6, 0.78),    # Blue-gray
    'Mn': (0.61, 0.48, 0.78),   # Purple-gray
    'Fe': (0.88, 0.4, 0.2),     # Orange-brown
    'Co': (0.94, 0.56, 0.63),   # Pink
    'Ni': (0.31, 0.82, 0.31),   # Green
    'Cu': (0.78, 0.5, 0.2),     # Copper
    'Zn': (0.49, 0.5, 0.69),    # Blue-gray
    'Ga': (0.76, 0.56, 0.56),   # Pink-gray
    'Ge': (0.4, 0.56, 0.56),    # Gray-green
    'As': (0.74, 0.5, 0.89),    # Purple
    'Se': (1.0, 0.63, 0.0),     # Orange
    'Br': (0.65, 0.16, 0.16),   # Dark red
    'Kr': (0.36, 0.72, 0.82),   # Cyan
    'Rb': (0.44, 0.18, 0.69),   # Purple
    'Sr': (0.0, 1.0, 0.0),      # Green
    'Y': (0.58, 1.0, 1.0),      # Cyan
    'Zr': (0.58, 0.88, 0.88),   # Light cyan
    'Nb': (0.45, 0.76, 0.79),   # Cyan
    'Mo': (0.33, 0.71, 0.71),   # Cyan
    'Tc': (0.23, 0.62, 0.62),   # Dark cyan
    'Ru': (0.14, 0.56, 0.56),   # Dark cyan
    'Rh': (0.04, 0.49, 0.55),   # Dark cyan
    'Pd': (0.0, 0.41, 0.52),    # Dark cyan
    'Ag': (0.75, 0.75, 0.75),   # Silver
    'Cd': (1.0, 0.85, 0.56),    # Yellow
    'In': (0.65, 0.46, 0.45),   # Brown
    'Sn': (0.4, 0.5, 0.5),      # Gray
    'Sb': (0.62, 0.39, 0.71),   # Purple
    'Te': (0.83, 0.48, 0.0),    # Orange
    'I': (0.58, 0.0, 0.58),     # Purple
    'Xe': (0.26, 0.62, 0.69),   # Cyan
    'Cs': (0.34, 0.09, 0.56),   # Dark purple
    'Ba': (0.0, 0.79, 0.0),     # Green
    'La': (0.44, 0.83, 1.0),    # Light blue
    'Ce': (1.0, 1.0, 0.78),     # Light yellow
    'Pr': (0.85, 1.0, 0.78),    # Light green-yellow
    'Nd': (0.78, 1.0, 0.78),    # Light green
    'Pm': (0.64, 1.0, 0.78),    # Light green
    'Sm': (0.56, 1.0, 0.78),    # Light green
    'Eu': (0.38, 1.0, 0.78),    # Light green
    'Gd': (0.27, 1.0, 0.78),    # Light green
    'Tb': (0.19, 1.0, 0.78),    # Light green
    'Dy': (0.12, 1.0, 0.78),    # Light green
    'Ho': (0.0, 1.0, 0.61),     # Green
    'Er': (0.0, 0.9, 0.46),     # Green
    'Tm': (0.0, 0.83, 0.32),    # Green
    'Yb': (0.0, 0.75, 0.22),    # Green
    'Lu': (0.0, 0.67, 0.14),    # Dark green
    'Hf': (0.3, 0.76, 1.0),     # Light blue
    'Ta': (0.3, 0.65, 1.0),     # Blue
    'W': (0.13, 0.58, 0.84),    # Blue
    'Re': (0.15, 0.49, 0.67),   # Blue
    'Os': (0.15, 0.4, 0.59),    # Blue
    'Ir': (0.09, 0.33, 0.53),   # Dark blue
    'Pt': (0.82, 0.82, 0.88),   # Light gray
    'Au': (1.0, 0.82, 0.14),    # Gold
    'Hg': (0.72, 0.72, 0.82),   # Light gray
    'Tl': (0.65, 0.33, 0.3),    # Brown
    'Pb': (0.34, 0.35, 0.38),   # Dark gray
    'Bi': (0.62, 0.31, 0.71),   # Purple
    'Po': (0.67, 0.36, 0.0),    # Orange-brown
    'At': (0.46, 0.31, 0.27),   # Brown
    'Rn': (0.26, 0.51, 0.59),   # Cyan
    'Fr': (0.26, 0.0, 0.4),     # Dark purple
    'Ra': (0.0, 0.49, 0.0),     # Green
    'Ac': (0.44, 0.67, 0.98),   # Light blue
    'Th': (0.0, 0.73, 1.0),     # Cyan
    'Pa': (0.0, 0.63, 1.0),     # Blue
    'U': (0.0, 0.56, 1.0),      # Blue
    'Np': (0.0, 0.5, 1.0),      # Blue
    'Pu': (0.0, 0.42, 1.0),     # Blue
    'Am': (0.33, 0.36, 0.95),   # Blue
    'Cm': (0.47, 0.36, 0.89),   # Purple
    'Bk': (0.54, 0.31, 0.89),   # Purple
    'Cf': (0.63, 0.21, 0.83),   # Purple
    'Es': (0.7, 0.12, 0.83),    # Purple
    'Fm': (0.7, 0.12, 0.73),    # Purple
    'Md': (0.7, 0.05, 0.65),    # Purple
    'No': (0.74, 0.05, 0.53),   # Purple
    'Lr': (0.78, 0.0, 0.4),     # Purple
    'Rf': (0.8, 0.0, 0.35),     # Purple-red
    'Db': (0.82, 0.0, 0.31),    # Purple-red
    'Sg': (0.85, 0.0, 0.27),    # Red
    'Bh': (0.88, 0.0, 0.22),    # Red
    'Hs': (0.9, 0.0, 0.18),     # Red
    'Mt': (0.92, 0.0, 0.15),    # Red
    'Ds': (0.93, 0.0, 0.14),    # Red
    'Rg': (0.94, 0.0, 0.13),    # Red
    'Cn': (0.95, 0.0, 0.12),    # Red
    'Nh': (0.96, 0.0, 0.11),    # Red
    'Fl': (0.97, 0.0, 0.1),     # Red
    'Mc': (0.98, 0.0, 0.09),    # Red
    'Lv': (0.99, 0.0, 0.08),    # Red
    'Ts': (0.99, 0.0, 0.07),    # Red
    'Og': (0.99, 0.0, 0.06),    # Red
}

# Atomic radii (relative scale for visualization, in Angstroms)
ATOMIC_RADII = {
    'H': 0.25, 'He': 0.31, 'Li': 0.76, 'Be': 0.59, 'B': 0.49,
    'C': 0.35, 'N': 0.32, 'O': 0.30, 'F': 0.29, 'Ne': 0.38,
    'Na': 0.95, 'Mg': 0.72, 'Al': 0.54, 'Si': 0.53, 'P': 0.52,
    'S': 0.51, 'Cl': 0.50, 'Ar': 0.71, 'K': 1.14, 'Ca': 0.97,
    'Sc': 0.73, 'Ti': 0.68, 'V': 0.64, 'Cr': 0.62, 'Mn': 0.65,
    'Fe': 0.64, 'Co': 0.63, 'Ni': 0.62, 'Cu': 0.64, 'Zn': 0.69,
    'Ga': 0.61, 'Ge': 0.60, 'As': 0.58, 'Se': 0.57, 'Br': 0.56,
    'Kr': 0.88, 'Rb': 1.22, 'Sr': 1.05, 'Y': 0.90, 'Zr': 0.79,
    'Nb': 0.74, 'Mo': 0.70, 'Tc': 0.67, 'Ru': 0.68, 'Rh': 0.68,
    'Pd': 0.69, 'Ag': 0.72, 'Cd': 0.78, 'In': 0.81, 'Sn': 0.77,
    'Sb': 0.76, 'Te': 0.74, 'I': 0.71, 'Xe': 1.08, 'Cs': 1.34,
    'Ba': 1.15, 'La': 1.06, 'Ce': 1.04, 'Pr': 1.02, 'Nd': 1.01,
    'Pm': 0.99, 'Sm': 0.98, 'Eu': 0.98, 'Gd': 0.96, 'Tb': 0.94,
    'Dy': 0.93, 'Ho': 0.92, 'Er': 0.90, 'Tm': 0.90, 'Yb': 0.87,
    'Lu': 0.87, 'Hf': 0.78, 'Ta': 0.70, 'W': 0.68, 'Re': 0.67,
    'Os': 0.68, 'Ir': 0.68, 'Pt': 0.69, 'Au': 0.71, 'Hg': 0.76,
    'Tl': 0.88, 'Pb': 0.88, 'Bi': 0.93, 'Po': 0.97, 'At': 1.02,
    'Rn': 1.20, 'Fr': 1.48, 'Ra': 1.22, 'Ac': 1.18, 'Th': 1.08,
    'Pa': 1.04, 'U': 1.03, 'Np': 1.01, 'Pu': 1.00, 'Am': 0.99,
    'Cm': 0.99, 'Bk': 0.97, 'Cf': 0.96, 'Es': 0.95, 'Fm': 0.95,
    'Md': 0.94, 'No': 0.93, 'Lr': 0.88, 'Rf': 0.80, 'Db': 0.76,
    'Sg': 0.72, 'Bh': 0.68, 'Hs': 0.64, 'Mt': 0.62, 'Ds': 0.62,
    'Rg': 0.62, 'Cn': 0.62, 'Nh': 0.62, 'Fl': 0.62, 'Mc': 0.62,
    'Lv': 0.62, 'Ts': 0.62, 'Og': 0.62,
}

# Helper function to get element by atomic number
def get_element_by_number(atomic_number):
    """Get element symbol by atomic number"""
    for symbol, data in PERIODIC_TABLE.items():
        if data[0] == atomic_number:
            return symbol
    return None

# Helper function to get electron configuration as string
def get_electron_config_string(symbol):
    """Get formatted electron configuration string"""
    if symbol not in PERIODIC_TABLE:
        return "Unknown"
    config = PERIODIC_TABLE[symbol][3]
    shells = ['K', 'L', 'M', 'N', 'O', 'P', 'Q']
    return ", ".join([f"{shells[i]}={n}" for i, n in enumerate(config) if n > 0])

# Helper to get all elements sorted by atomic number
def get_all_elements_sorted():
    """Get list of all element symbols sorted by atomic number"""
    return sorted(PERIODIC_TABLE.keys(), key=lambda x: PERIODIC_TABLE[x][0])
