"""
Molecule visualization using ball-and-stick model
Atoms are represented as colored spheres, bonds as cylinders
"""

import numpy as np
import math
import os
import sys

# Add path for libs
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from libs.transform import identity, translate, scale, rotate

# Import atom configuration
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.atom_data import ATOM_COLORS, ATOM_RADII, BOND_COLOR, MOLECULES
from models.primitives import Sphere, Cylinder, TextLabel


class Molecule:
    """
    Ball-and-stick model of a molecule.
    Atoms are spheres with element-specific colors.
    Bonds are cylinders connecting atoms.
    """
    
    def __init__(self, vert_shader, frag_shader, molecule_data, atom_scale=1.0, 
                 bond_radius=0.08, animate=False, show_labels=True):
        self.vert_shader = vert_shader
        self.frag_shader = frag_shader
        self.molecule_data = molecule_data
        self.atom_scale = atom_scale
        self.bond_radius = bond_radius
        self.animate = animate
        self.show_labels = show_labels
        self.time = 0.0
        self.vibration_amplitude = 0.05
        
        # Store atom and bond objects
        self.atoms = []  # List of {'sphere': Sphere, 'element': str, 'position': np.array, 'label': TextLabel}
        self.bonds = []  # List of {'cylinder': Cylinder, 'start': int, 'end': int, 'length': float}
        
    def setup(self):
        """Setup the molecule model"""
        # Create atom spheres
        for element, position in self.molecule_data['atoms']:
            color = ATOM_COLORS.get(element, (0.5, 0.5, 0.5))
            radius = ATOM_RADII.get(element, 0.3) * self.atom_scale
            
            sphere = Sphere(
                self.vert_shader, self.frag_shader,
                radius=radius,
                slices=24, stacks=12,
                color=color
            ).setup()
            
            # Create text label for atom
            label = TextLabel(
                self.vert_shader, self.frag_shader,
                text=element,
                color=(1.0, 1.0, 1.0),  # White text
                scale=0.2,
                font_size=48
            ).setup()
            
            self.atoms.append({
                'sphere': sphere,
                'element': element,
                'position': np.array(position, dtype=np.float32),
                'original_position': np.array(position, dtype=np.float32),
                'radius': radius,
                'label': label
            })
        
        # Create bond cylinders
        for start_idx, end_idx in self.molecule_data['bonds']:
            start_pos = np.array(self.molecule_data['atoms'][start_idx][1])
            end_pos = np.array(self.molecule_data['atoms'][end_idx][1])
            
            # Calculate bond length
            bond_vector = end_pos - start_pos
            bond_length = np.linalg.norm(bond_vector)
            
            cylinder = Cylinder(
                self.vert_shader, self.frag_shader,
                radius=self.bond_radius,
                height=bond_length,
                slices=12,
                color=BOND_COLOR
            ).setup()
            
            self.bonds.append({
                'cylinder': cylinder,
                'start_idx': start_idx,
                'end_idx': end_idx,
                'length': bond_length
            })
        
        return self
    
    def update(self, delta_time):
        """Update animation (molecular vibration)"""
        if self.animate:
            self.time += delta_time
            
            # Simple vibration - atoms oscillate slightly
            for i, atom_data in enumerate(self.atoms):
                # Each atom vibrates with different phase
                phase = i * 0.5
                offset = self.vibration_amplitude * math.sin(self.time * 3.0 + phase)
                
                # Vibrate along a random-ish direction based on atom index
                direction = np.array([
                    math.sin(i * 1.1),
                    math.cos(i * 1.3),
                    math.sin(i * 1.7)
                ], dtype=np.float32)
                direction = direction / np.linalg.norm(direction)
                
                atom_data['position'] = atom_data['original_position'] + offset * direction
    
    def _get_rotation_to_align(self, from_vec, to_vec):
        """Calculate rotation matrix to align from_vec to to_vec"""
        from_vec = np.array(from_vec, dtype=np.float32)
        to_vec = np.array(to_vec, dtype=np.float32)
        
        from_vec = from_vec / np.linalg.norm(from_vec)
        to_vec = to_vec / np.linalg.norm(to_vec)
        
        # Cross product gives rotation axis
        cross = np.cross(from_vec, to_vec)
        cross_len = np.linalg.norm(cross)
        
        if cross_len < 1e-6:
            # Vectors are parallel
            if np.dot(from_vec, to_vec) > 0:
                return identity()
            else:
                # 180 degree rotation around any perpendicular axis
                perp = np.array([1, 0, 0]) if abs(from_vec[0]) < 0.9 else np.array([0, 1, 0])
                return rotate(perp, 180)
        
        cross = cross / cross_len
        angle = math.degrees(math.acos(np.clip(np.dot(from_vec, to_vec), -1, 1)))
        
        return rotate(cross.tolist(), angle)
    
    def draw(self, projection, view, model, render_mode=1):
        """Draw the molecule"""
        # Draw atoms
        for atom_data in self.atoms:
            pos = atom_data['position']
            atom_model = model @ translate(pos[0], pos[1], pos[2])
            atom_data['sphere'].draw(projection, view, atom_model, render_mode)
            
            # Draw label below the atom
            if self.show_labels and atom_data['label'] is not None:
                radius = atom_data.get('radius', 0.3)
                label_offset = radius + 0.15  # Position label below atom
                label_pos = (pos[0], pos[1] - label_offset, pos[2])
                atom_data['label'].draw(projection, view, model, position=label_pos)
        
        # Draw bonds
        for bond_data in self.bonds:
            start_pos = self.atoms[bond_data['start_idx']]['position']
            end_pos = self.atoms[bond_data['end_idx']]['position']
            
            # Calculate bond midpoint
            midpoint = (start_pos + end_pos) / 2
            
            # Calculate bond direction
            bond_vector = end_pos - start_pos
            bond_length = np.linalg.norm(bond_vector)
            
            if bond_length < 1e-6:
                continue
            
            # Cylinder is initially along Y axis, need to rotate to bond direction
            y_axis = np.array([0, 1, 0], dtype=np.float32)
            rotation = self._get_rotation_to_align(y_axis, bond_vector)
            
            # Scale to current bond length
            scale_factor = bond_length / bond_data['length']
            
            bond_model = (model @ 
                         translate(midpoint[0], midpoint[1], midpoint[2]) @ 
                         rotation @
                         scale(1, scale_factor, 1))
            
            bond_data['cylinder'].draw(projection, view, bond_model, render_mode)
    
    def toggle_animation(self):
        """Toggle vibration animation on/off"""
        self.animate = not self.animate
        if not self.animate:
            # Reset positions
            for atom_data in self.atoms:
                atom_data['position'] = atom_data['original_position'].copy()
    
    def set_vibration_amplitude(self, amplitude):
        """Set vibration amplitude"""
        self.vibration_amplitude = amplitude


class MoleculeFactory:
    """Factory for creating predefined molecules"""
    
    @staticmethod
    def create(vert_shader, frag_shader, molecule_name, **kwargs):
        """Create a molecule by name"""
        if molecule_name not in MOLECULES:
            raise ValueError(f"Unknown molecule: {molecule_name}")
        
        molecule_data = MOLECULES[molecule_name]
        return Molecule(vert_shader, frag_shader, molecule_data, **kwargs)
    
    @staticmethod
    def get_available_molecules():
        """Return list of available molecule names"""
        return list(MOLECULES.keys())
    
    @staticmethod
    def get_molecule_name(molecule_key):
        """Get display name for a molecule"""
        if molecule_key in MOLECULES:
            return MOLECULES[molecule_key].get('name', molecule_key)
        return molecule_key
