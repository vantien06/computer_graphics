"""
Bohr Atom Model visualization
Represents an atom with nucleus (protons + neutrons) and orbiting electrons
"""

import numpy as np
import math
import os
import sys
import random

# Add path for libs
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from libs.transform import identity, translate, scale, rotate

# Import atom configuration
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.atom_data import (
    ATOM_COLORS, ELECTRON_CONFIG, NUCLEUS_COLOR, ELECTRON_COLOR, ORBITAL_RADII
)
from config.periodic_table_data import PERIODIC_TABLE, NEUTRON_COUNT
from models.primitives import Sphere, OrbitRing, TextLabel

# Orbit ring color (light blue/cyan)
ORBIT_COLOR = (0.3, 0.6, 0.9)

# Proton and Neutron colors
PROTON_COLOR = (1.0, 0.2, 0.2)     # Red for protons
NEUTRON_COLOR = (0.3, 0.3, 0.9)   # Blue for neutrons


class BohrAtom:
    """
    Bohr model of an atom with nucleus (protons + neutrons) and orbiting electrons.
    Electrons orbit in distinct shells according to electron configuration.
    Nucleus shows individual protons (red) and neutrons (blue).
    """
    
    def __init__(self, vert_shader, frag_shader, element='H', nucleus_radius=0.15, 
                 electron_radius=0.05, animate=True, show_label=True):
        self.vert_shader = vert_shader
        self.frag_shader = frag_shader
        self.element = element
        self.base_nucleus_radius = nucleus_radius
        self.electron_radius = electron_radius
        self.animate = animate
        self.show_label = show_label
        self.time = 0.0
        
        # Get electron configuration
        self.electron_config = ELECTRON_CONFIG.get(element, [1])
        self.atom_color = ATOM_COLORS.get(element, (0.5, 0.5, 0.5))
        
        # Get number of protons and neutrons
        self.num_protons = PERIODIC_TABLE.get(element, (1,))[0]  # Atomic number = protons
        self.num_neutrons = NEUTRON_COUNT.get(element, 0)
        
        # Create primitives
        self.protons = []      # List of proton spheres with positions
        self.neutrons = []     # List of neutron spheres with positions
        self.electrons = []    # List of (sphere, shell_idx, angle_offset)
        self.orbit_rings = []  # List of orbit rings for each shell
        self.element_label = None  # Text label for element name
        
        # Nucleon (proton/neutron) radius - smaller than nucleus
        self.nucleon_radius = 0.04
        
    def _generate_nucleus_positions(self, num_particles):
        """
        Generate 3D positions for particles in nucleus using sphere packing.
        Returns list of (x, y, z) positions.
        """
        if num_particles == 0:
            return []
        if num_particles == 1:
            return [(0, 0, 0)]
        
        positions = []
        
        # Use a modified sphere packing algorithm
        # Start with center particle(s) and build outward in shells
        
        # Calculate approximate radius needed based on number of particles
        # Using sphere packing density ~0.74
        total_volume = num_particles * (4/3 * math.pi * self.nucleon_radius**3)
        packing_efficiency = 0.6  # Leave some space between nucleons
        nucleus_volume = total_volume / packing_efficiency
        nucleus_radius = (3 * nucleus_volume / (4 * math.pi)) ** (1/3)
        
        # Generate positions using golden spiral on nested spheres
        placed = 0
        shell = 0
        
        while placed < num_particles:
            if shell == 0:
                # Center particle
                positions.append((0, 0, 0))
                placed += 1
            else:
                # Calculate number of particles for this shell
                shell_radius = shell * self.nucleon_radius * 2.2
                # Approximate surface area / particle cross-section
                max_in_shell = int(4 * math.pi * shell_radius**2 / (math.pi * (self.nucleon_radius * 1.8)**2))
                max_in_shell = max(6, max_in_shell)
                
                particles_in_shell = min(max_in_shell, num_particles - placed)
                
                # Use Fibonacci sphere for even distribution
                golden_ratio = (1 + math.sqrt(5)) / 2
                
                for i in range(particles_in_shell):
                    theta = 2 * math.pi * i / golden_ratio
                    phi = math.acos(1 - 2 * (i + 0.5) / particles_in_shell)
                    
                    x = shell_radius * math.sin(phi) * math.cos(theta)
                    y = shell_radius * math.sin(phi) * math.sin(theta)
                    z = shell_radius * math.cos(phi)
                    
                    # Add small random offset for natural look
                    jitter = self.nucleon_radius * 0.2
                    x += random.uniform(-jitter, jitter)
                    y += random.uniform(-jitter, jitter)
                    z += random.uniform(-jitter, jitter)
                    
                    positions.append((x, y, z))
                    placed += 1
                    
                    if placed >= num_particles:
                        break
            
            shell += 1
        
        return positions
        
    def setup(self):
        """Setup the atom model"""
        # Generate nucleus particle positions
        total_nucleons = self.num_protons + self.num_neutrons
        all_positions = self._generate_nucleus_positions(total_nucleons)
        
        # Shuffle positions to mix protons and neutrons
        random.seed(42 + self.num_protons)  # Consistent for same element
        random.shuffle(all_positions)
        
        # Create proton spheres
        self.protons = []
        for i in range(min(self.num_protons, len(all_positions))):
            pos = all_positions[i]
            proton = Sphere(
                self.vert_shader, self.frag_shader,
                radius=self.nucleon_radius,
                slices=12, stacks=8,
                color=PROTON_COLOR
            ).setup()
            self.protons.append({
                'sphere': proton,
                'position': pos
            })
        
        # Create neutron spheres
        self.neutrons = []
        for i in range(self.num_protons, min(total_nucleons, len(all_positions))):
            pos = all_positions[i]
            neutron = Sphere(
                self.vert_shader, self.frag_shader,
                radius=self.nucleon_radius,
                slices=12, stacks=8,
                color=NEUTRON_COLOR
            ).setup()
            self.neutrons.append({
                'sphere': neutron,
                'position': pos
            })
        
        # Create electron spheres for each shell
        self.electrons = []
        for shell_idx, num_electrons in enumerate(self.electron_config):
            for e_idx in range(num_electrons):
                # Calculate initial angle offset for even distribution
                angle_offset = (2 * math.pi * e_idx) / num_electrons
                
                electron = Sphere(
                    self.vert_shader, self.frag_shader,
                    radius=self.electron_radius,
                    slices=12, stacks=6,
                    color=ELECTRON_COLOR
                ).setup()
                
                self.electrons.append({
                    'sphere': electron,
                    'shell': shell_idx,
                    'angle_offset': angle_offset,
                    'orbit_tilt': (shell_idx * 30) % 90  # Tilt orbits for 3D effect
                })
        
        # Create orbit rings for each shell
        self.orbit_rings = []
        for shell_idx in range(len(self.electron_config)):
            orbital_radius = ORBITAL_RADII[shell_idx] if shell_idx < len(ORBITAL_RADII) else ORBITAL_RADII[-1] + 0.3 * (shell_idx - len(ORBITAL_RADII) + 1)
            orbit_tilt = (shell_idx * 30) % 90
            
            orbit_ring = OrbitRing(
                self.vert_shader, self.frag_shader,
                radius=orbital_radius,
                segments=48,
                color=ORBIT_COLOR
            ).setup()
            
            self.orbit_rings.append({
                'ring': orbit_ring,
                'shell': shell_idx,
                'tilt': orbit_tilt
            })
        
        # Create element label
        self.element_label = TextLabel(
            self.vert_shader, self.frag_shader,
            text=self.element,
            color=(1.0, 1.0, 1.0),  # White text
            scale=0.25,
            font_size=64
        ).setup()
        
        return self
    
    def update(self, delta_time):
        """Update animation"""
        if self.animate:
            self.time += delta_time
    
    def draw(self, projection, view, model, render_mode=1):
        """Draw the Bohr atom model"""
        # Draw orbit rings first (behind electrons)
        for orbit_data in self.orbit_rings:
            tilt = orbit_data['tilt']
            # Orbit ring is in XZ plane, rotate to match electron orbit plane
            # Rotate 90 degrees around X to go from XZ to XY, then tilt around Z
            orbit_model = model @ rotate((0, 0, 1), tilt) @ rotate((1, 0, 0), 90)
            orbit_data['ring'].draw(projection, view, orbit_model, render_mode)
        
        # Draw protons in nucleus
        for proton_data in self.protons:
            pos = proton_data['position']
            proton_model = model @ translate(pos[0], pos[1], pos[2])
            proton_data['sphere'].draw(projection, view, proton_model, render_mode)
        
        # Draw neutrons in nucleus
        for neutron_data in self.neutrons:
            pos = neutron_data['position']
            neutron_model = model @ translate(pos[0], pos[1], pos[2])
            neutron_data['sphere'].draw(projection, view, neutron_model, render_mode)
        
        # Draw element label below nucleus
        if self.show_label and self.element_label is not None:
            # Calculate nucleus size for label positioning
            total_nucleons = self.num_protons + self.num_neutrons
            nucleus_size = max(0.15, self.nucleon_radius * (total_nucleons ** (1/3)) * 1.5)
            label_offset = nucleus_size + 0.2
            self.element_label.draw(projection, view, model, position=(0, -label_offset, 0))
        
        # Draw electrons in orbits
        for electron_data in self.electrons:
            shell_idx = electron_data['shell']
            angle_offset = electron_data['angle_offset']
            orbit_tilt = electron_data['orbit_tilt']
            
            # Calculate orbital radius
            orbital_radius = ORBITAL_RADII[shell_idx] if shell_idx < len(ORBITAL_RADII) else ORBITAL_RADII[-1] + 0.3 * (shell_idx - len(ORBITAL_RADII) + 1)
            
            # Calculate current angle (animated)
            # Outer shells rotate slower
            speed = 2.0 / (shell_idx + 1)
            current_angle = angle_offset + self.time * speed
            
            # Electron position in XY plane (before tilt)
            x = orbital_radius * math.cos(current_angle)
            y = orbital_radius * math.sin(current_angle)
            
            # Apply same transformation as orbit ring: tilt around Z axis
            # After rotating by orbit_tilt around Z:
            # x' = x * cos(tilt) - y * sin(tilt)
            # y' = x * sin(tilt) + y * cos(tilt)
            tilt_rad = math.radians(orbit_tilt)
            x_new = x * math.cos(tilt_rad) - y * math.sin(tilt_rad)
            y_new = x * math.sin(tilt_rad) + y * math.cos(tilt_rad)
            
            # Create electron model matrix
            electron_model = model @ translate(x_new, y_new, 0)
            
            electron_data['sphere'].draw(projection, view, electron_model, render_mode)
    
    def draw_orbits(self, projection, view, model, render_mode=1):
        """Draw orbital paths (optional, for visualization)"""
        # This could draw circles representing orbital paths
        # For now, we only draw the electrons
        pass
    
    def set_element(self, element):
        """Change the element being displayed"""
        if element != self.element and element in ELECTRON_CONFIG:
            self.element = element
            self.electron_config = ELECTRON_CONFIG[element]
            self.atom_color = ATOM_COLORS.get(element, (0.5, 0.5, 0.5))
            
            # Update proton and neutron counts
            self.num_protons = PERIODIC_TABLE.get(element, (1,))[0]
            self.num_neutrons = NEUTRON_COUNT.get(element, 0)
            
            # Update element label
            if self.element_label is not None:
                self.element_label.set_text(element)
            
            # Regenerate nucleus particles
            total_nucleons = self.num_protons + self.num_neutrons
            all_positions = self._generate_nucleus_positions(total_nucleons)
            
            # Shuffle positions
            random.seed(42 + self.num_protons)
            random.shuffle(all_positions)
            
            # Rebuild protons
            self.protons = []
            for i in range(min(self.num_protons, len(all_positions))):
                pos = all_positions[i]
                proton = Sphere(
                    self.vert_shader, self.frag_shader,
                    radius=self.nucleon_radius,
                    slices=12, stacks=8,
                    color=PROTON_COLOR
                ).setup()
                self.protons.append({
                    'sphere': proton,
                    'position': pos
                })
            
            # Rebuild neutrons
            self.neutrons = []
            for i in range(self.num_protons, min(total_nucleons, len(all_positions))):
                pos = all_positions[i]
                neutron = Sphere(
                    self.vert_shader, self.frag_shader,
                    radius=self.nucleon_radius,
                    slices=12, stacks=8,
                    color=NEUTRON_COLOR
                ).setup()
                self.neutrons.append({
                    'sphere': neutron,
                    'position': pos
                })
            
            # Rebuild electrons
            self.electrons = []
            for shell_idx, num_electrons in enumerate(self.electron_config):
                for e_idx in range(num_electrons):
                    angle_offset = (2 * math.pi * e_idx) / num_electrons
                    electron = Sphere(
                        self.vert_shader, self.frag_shader,
                        radius=self.electron_radius,
                        slices=12, stacks=6,
                        color=ELECTRON_COLOR
                    ).setup()
                    self.electrons.append({
                        'sphere': electron,
                        'shell': shell_idx,
                        'angle_offset': angle_offset,
                        'orbit_tilt': (shell_idx * 30) % 90
                    })
            
            # Rebuild orbit rings
            self.orbit_rings = []
            for shell_idx in range(len(self.electron_config)):
                orbital_radius = ORBITAL_RADII[shell_idx] if shell_idx < len(ORBITAL_RADII) else ORBITAL_RADII[-1] + 0.3 * (shell_idx - len(ORBITAL_RADII) + 1)
                orbit_tilt = (shell_idx * 30) % 90
                
                orbit_ring = OrbitRing(
                    self.vert_shader, self.frag_shader,
                    radius=orbital_radius,
                    segments=48,
                    color=ORBIT_COLOR
                ).setup()
                
                self.orbit_rings.append({
                    'ring': orbit_ring,
                    'shell': shell_idx,
                    'tilt': orbit_tilt
                })
    
    def set_neutrons(self, num_neutrons):
        """
        Set the number of neutrons (change isotope).
        This only rebuilds the nucleus, keeping electrons the same.
        """
        if num_neutrons != self.num_neutrons and num_neutrons >= 0:
            self.num_neutrons = num_neutrons
            
            # Regenerate nucleus particles only
            total_nucleons = self.num_protons + self.num_neutrons
            all_positions = self._generate_nucleus_positions(total_nucleons)
            
            # Shuffle positions
            random.seed(42 + self.num_protons + self.num_neutrons)
            random.shuffle(all_positions)
            
            # Rebuild protons
            self.protons = []
            for i in range(min(self.num_protons, len(all_positions))):
                pos = all_positions[i]
                proton = Sphere(
                    self.vert_shader, self.frag_shader,
                    radius=self.nucleon_radius,
                    slices=12, stacks=8,
                    color=PROTON_COLOR
                ).setup()
                self.protons.append({
                    'sphere': proton,
                    'position': pos
                })
            
            # Rebuild neutrons
            self.neutrons = []
            for i in range(self.num_protons, min(total_nucleons, len(all_positions))):
                pos = all_positions[i]
                neutron = Sphere(
                    self.vert_shader, self.frag_shader,
                    radius=self.nucleon_radius,
                    slices=12, stacks=8,
                    color=NEUTRON_COLOR
                ).setup()
                self.neutrons.append({
                    'sphere': neutron,
                    'position': pos
                })
    
    def get_mass_number(self):
        """Get the mass number (A = protons + neutrons)"""
        return self.num_protons + self.num_neutrons
    
    def get_isotope_notation(self):
        """Get the isotope notation (e.g., ¹²C)"""
        mass = self.get_mass_number()
        # Unicode superscript numbers
        superscripts = {'0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴',
                       '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹'}
        mass_str = ''.join(superscripts.get(d, d) for d in str(mass))
        return f"{mass_str}{self.element}"
    
    def toggle_animation(self):
        """Toggle animation on/off"""
        self.animate = not self.animate
    
    def get_available_elements(self):
        """Return list of available elements"""
        return list(ELECTRON_CONFIG.keys())
