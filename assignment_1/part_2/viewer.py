"""
Main viewer for Atom and Molecule Visualization
GLFW window with Tkinter control panel
"""

import os
import sys

os.system('cls' if os.name == 'nt' else 'clear')

import OpenGL.GL as GL
import glfw
import numpy as np
import tkinter as tk
from tkinter import ttk
import time

# Add path for libs
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from libs.transform import Trackball, identity, translate, scale
from models.bohr_atom import BohrAtom
from models.molecules import Molecule, MoleculeFactory
from models.primitives import ScreenTextLabel
from config.atom_data import ELECTRON_CONFIG, MOLECULES
from config.periodic_table_data import (
    PERIODIC_TABLE, ELEMENT_CATEGORIES, get_electron_config_string,
    ISOTOPES, NEUTRON_COUNT, get_isotopes, get_default_neutrons
)
from config.periodic_table_gui import PeriodicTableWindow

# View mode constants
VIEW_BOHR_ATOM = 0
VIEW_MOLECULE = 1

# Render mode constants
RENDER_FLAT = 0
RENDER_GOURAUD = 1
RENDER_PHONG = 2


class AtomMoleculeViewer:
    """GLFW viewer with Tkinter control panel for atom and molecule visualization"""
    
    def __init__(self, width=800, height=800):
        self.width = width
        self.height = height
        self.running = True
        
        # Animation timing
        self.last_time = 0.0
        self.delta_time = 0.0
        
        # Periodic table window reference
        self.periodic_table_window = None
        
        # Create Tkinter window first
        self._create_control_panel()
        
        # Initialize GLFW
        if not glfw.init():
            raise RuntimeError("Failed to initialize GLFW")
        
        # OpenGL context hints
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
        glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, GL.GL_TRUE)
        glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
        glfw.window_hint(glfw.RESIZABLE, True)
        glfw.window_hint(glfw.DEPTH_BITS, 16)
        glfw.window_hint(glfw.DOUBLEBUFFER, True)
        
        self.win = glfw.create_window(width, height, 
                                       'Atom & Molecule Viewer - Assignment 2', 
                                       None, None)
        if not self.win:
            glfw.terminate()
            raise RuntimeError("Failed to create GLFW window")
        
        glfw.make_context_current(self.win)
        
        # Initialize trackball
        self.trackball = Trackball(distance=5.0)
        self.mouse = (0, 0)
        
        # Register event handlers
        glfw.set_key_callback(self.win, self.on_key)
        glfw.set_cursor_pos_callback(self.win, self.on_mouse_move)
        glfw.set_scroll_callback(self.win, self.on_scroll)
        glfw.set_window_close_callback(self.win, self.on_window_close)
        
        # Print OpenGL info
        print('OpenGL', GL.glGetString(GL.GL_VERSION).decode() + ', GLSL',
              GL.glGetString(GL.GL_SHADING_LANGUAGE_VERSION).decode() +
              ', Renderer', GL.glGetString(GL.GL_RENDERER).decode())
        
        # OpenGL settings
        GL.glClearColor(0.1, 0.1, 0.15, 1.0)
        GL.glEnable(GL.GL_DEPTH_TEST)
        GL.glDepthFunc(GL.GL_LESS)
        
        # State
        self.view_mode = VIEW_BOHR_ATOM
        self.render_mode = RENDER_PHONG
        self.current_element = 'C'
        self.current_molecule = 'H2O'
        self.animate = True
        self.show_name = True  # Show name label at bottom-left
        
        # Models
        self.bohr_atom = None
        self.molecules = {}
        self.screen_name_label = None  # Screen-space name label
        
        # Load models
        self._load_models()
        
        self.last_time = glfw.get_time()
    
    def _create_control_panel(self):
        """Create Tkinter control panel"""
        self.root = tk.Tk()
        self.root.title("Control Panel - Assignment 2")
        self.root.geometry("350x700")
        self.root.resizable(False, True)
        
        # Variables
        self.view_var = tk.IntVar(value=VIEW_BOHR_ATOM)
        self.render_var = tk.IntVar(value=RENDER_PHONG)
        self.element_var = tk.StringVar(value='C')
        self.molecule_var = tk.StringVar(value='H2O')
        self.animate_var = tk.BooleanVar(value=True)
        self.show_name_var = tk.BooleanVar(value=True)  # Show name label
        
        # Create scrollable frame
        main_canvas = tk.Canvas(self.root)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=main_canvas.yview)
        scrollable_frame = ttk.Frame(main_canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )
        
        main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=scrollbar.set)
        
        # === View Mode Selection ===
        view_frame = ttk.LabelFrame(scrollable_frame, text="View Mode", padding=10)
        view_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Radiobutton(view_frame, text="Bohr Atom Model", 
                       variable=self.view_var, value=VIEW_BOHR_ATOM,
                       command=self._on_view_change).pack(anchor="w")
        ttk.Radiobutton(view_frame, text="Molecule (Ball-and-Stick)", 
                       variable=self.view_var, value=VIEW_MOLECULE,
                       command=self._on_view_change).pack(anchor="w")
        
        # === Bohr Atom Settings ===
        self.atom_frame = ttk.LabelFrame(scrollable_frame, text="Bohr Atom Settings", padding=10)
        self.atom_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(self.atom_frame, text="Select Element:", 
                 font=('TkDefaultFont', 9, 'bold')).pack(anchor="w")
        
        # Element selection frame
        element_select_frame = ttk.Frame(self.atom_frame)
        element_select_frame.pack(fill="x", padx=10, pady=5)
        
        # Current element display
        self.element_display = ttk.Label(
            element_select_frame, 
            text="C", 
            font=('TkDefaultFont', 16, 'bold'),
            width=4
        )
        self.element_display.pack(side="left", padx=5)
        
        # Element selection as combobox (with all 118 elements)
        elements = sorted(ELECTRON_CONFIG.keys(), key=lambda x: PERIODIC_TABLE[x][0])
        self.element_combo = ttk.Combobox(self.atom_frame, textvariable=self.element_var, 
                                          values=elements, state="readonly", width=8)
        self.element_combo.pack(anchor="w", padx=10, pady=5)
        self.element_combo.bind('<<ComboboxSelected>>', self._on_element_change)
        
        # Button to open periodic table
        periodic_btn = ttk.Button(
            self.atom_frame, 
            text="🔬 Open Periodic Table",
            command=self._open_periodic_table
        )
        periodic_btn.pack(anchor="w", padx=10, pady=5)
        
        # Element info label
        self.element_info = ttk.Label(self.atom_frame, text="", wraplength=300)
        self.element_info.pack(anchor="w", padx=10)
        self._update_element_info()
        
        # === Isotope Settings ===
        self.isotope_frame = ttk.LabelFrame(scrollable_frame, text="⚛️ Isotope", padding=10)
        self.isotope_frame.pack(fill="x", padx=10, pady=5)
        
        # Isotope selection info
        ttk.Label(self.isotope_frame, text="Select Isotope:", 
                 font=('TkDefaultFont', 9, 'bold')).pack(anchor="w")
        
        # Isotope combobox
        self.isotope_var = tk.StringVar()
        self.isotope_combo = ttk.Combobox(self.isotope_frame, textvariable=self.isotope_var,
                                          state="readonly", width=25)
        self.isotope_combo.pack(anchor="w", padx=10, pady=5)
        self.isotope_combo.bind('<<ComboboxSelected>>', self._on_isotope_change)
        
        # Manual neutron adjustment
        ttk.Label(self.isotope_frame, text="Or adjust neutron count:", 
                 font=('TkDefaultFont', 8)).pack(anchor="w", padx=10)
        
        neutron_frame = ttk.Frame(self.isotope_frame)
        neutron_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(neutron_frame, text="-", width=3, 
                  command=self._decrease_neutrons).pack(side="left")
        
        self.neutron_var = tk.IntVar(value=NEUTRON_COUNT.get('C', 6))
        self.neutron_spinbox = ttk.Spinbox(
            neutron_frame, from_=0, to=200, width=5,
            textvariable=self.neutron_var,
            command=self._on_neutron_spinbox_change
        )
        self.neutron_spinbox.pack(side="left", padx=5)
        self.neutron_spinbox.bind('<Return>', self._on_neutron_spinbox_change)
        
        ttk.Button(neutron_frame, text="+", width=3,
                  command=self._increase_neutrons).pack(side="left")
        
        ttk.Label(neutron_frame, text="neutrons").pack(side="left", padx=5)
        
        # Isotope info display
        self.isotope_info = ttk.Label(self.isotope_frame, text="", wraplength=300, 
                                      font=('TkDefaultFont', 9))
        self.isotope_info.pack(anchor="w", padx=10, pady=5)
        
        # Initialize isotope UI
        self._update_isotope_ui()
        
        # === Molecule Settings ===
        self.molecule_frame = ttk.LabelFrame(scrollable_frame, text="Molecule Settings", padding=10)
        self.molecule_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(self.molecule_frame, text="Select Molecule:", 
                 font=('TkDefaultFont', 9, 'bold')).pack(anchor="w")
        
        # Molecule selection using Combobox (supports many molecules)
        molecules = list(MOLECULES.keys())
        molecule_display = [f"{mol} - {MOLECULES[mol].get('name', mol)}" for mol in molecules]
        self.molecule_combo = ttk.Combobox(self.molecule_frame, textvariable=self.molecule_var,
                                           values=molecules, state="readonly", width=20)
        self.molecule_combo.pack(anchor="w", padx=10, pady=5)
        self.molecule_combo.set('H2O')
        self.molecule_combo.bind('<<ComboboxSelected>>', self._on_molecule_change)
        
        # Molecule info label
        self.molecule_info = ttk.Label(self.molecule_frame, text="", wraplength=300)
        self.molecule_info.pack(anchor="w", padx=10)
        self._update_molecule_info()
        
        # === Rendering Mode ===
        render_frame = ttk.LabelFrame(scrollable_frame, text="Rendering Mode", padding=10)
        render_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Radiobutton(render_frame, text="Flat Color", 
                       variable=self.render_var, value=RENDER_FLAT,
                       command=self._on_render_change).pack(anchor="w")
        ttk.Radiobutton(render_frame, text="Gouraud Shading", 
                       variable=self.render_var, value=RENDER_GOURAUD,
                       command=self._on_render_change).pack(anchor="w")
        ttk.Radiobutton(render_frame, text="Phong Shading", 
                       variable=self.render_var, value=RENDER_PHONG,
                       command=self._on_render_change).pack(anchor="w")
        
        # === Animation Control ===
        anim_frame = ttk.LabelFrame(scrollable_frame, text="Animation", padding=10)
        anim_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Checkbutton(anim_frame, text="Enable Animation", 
                       variable=self.animate_var,
                       command=self._on_animate_change).pack(anchor="w")
        
        ttk.Label(anim_frame, text="• Bohr: Electrons orbit nucleus", 
                 font=('TkDefaultFont', 8)).pack(anchor="w", padx=20)
        ttk.Label(anim_frame, text="• Molecule: Vibration effect", 
                 font=('TkDefaultFont', 8)).pack(anchor="w", padx=20)
        
        # === Display Options ===
        display_frame = ttk.LabelFrame(scrollable_frame, text="Display Options", padding=10)
        display_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Checkbutton(display_frame, text="Show Name (bottom-left)", 
                       variable=self.show_name_var,
                       command=self._on_show_name_change).pack(anchor="w")
        
        ttk.Label(display_frame, text="• Shows atom/molecule name", 
                 font=('TkDefaultFont', 8)).pack(anchor="w", padx=20)
        
        # === Instructions ===
        inst_frame = ttk.LabelFrame(scrollable_frame, text="Controls", padding=10)
        inst_frame.pack(fill="x", padx=10, pady=5)
        
        instructions = [
            "Left-click + drag: Rotate",
            "Right-click + drag: Pan",
            "Scroll: Zoom",
            "ESC/Q: Quit",
            "A: Toggle animation",
            "1/2: Switch view mode",
            "P: Open Periodic Table"
        ]
        
        for inst in instructions:
            ttk.Label(inst_frame, text=inst).pack(anchor="w")
        
        # === Legend ===
        legend_frame = ttk.LabelFrame(scrollable_frame, text="Color Legend", padding=10)
        legend_frame.pack(fill="x", padx=10, pady=5)
        
        colors = [
            ("Hydrogen (H)", "#FFFFFF", "white"),
            ("Carbon (C)", "#333333", "dark gray"),
            ("Oxygen (O)", "#FF0000", "red"),
            ("Nitrogen (N)", "#0000FF", "blue"),
            ("Electrons", "#3388FF", "blue"),
            ("Nucleus", "#CC5555", "reddish"),
            ("Bonds", "#999999", "gray"),
        ]
        
        for name, hex_color, _ in colors:
            frame = ttk.Frame(legend_frame)
            frame.pack(fill="x", pady=1)
            
            color_box = tk.Label(frame, bg=hex_color, width=3, height=1, 
                                relief="solid", borderwidth=1)
            color_box.pack(side="left", padx=5)
            ttk.Label(frame, text=name).pack(side="left")
        
        # Pack scrollbar and canvas
        scrollbar.pack(side="right", fill="y")
        main_canvas.pack(side="left", fill="both", expand=True)
        
        # Mouse wheel scrolling
        def _on_mousewheel(event):
            main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        main_canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self._on_panel_close)
    
    def _update_element_info(self):
        """Update element information label"""
        element = self.element_var.get()
        if element in ELECTRON_CONFIG:
            config = ELECTRON_CONFIG[element]
            shells = ['K', 'L', 'M', 'N', 'O', 'P', 'Q']
            config_str = ", ".join([f"{shells[i]}={n}" for i, n in enumerate(config) if n > 0])
            total = sum(config)
            
            # Get element name from periodic table
            if element in PERIODIC_TABLE:
                name = PERIODIC_TABLE[element][1]
                atomic_num = PERIODIC_TABLE[element][0]
                self.element_info.config(
                    text=f"Element: {name} (Z={atomic_num})\n"
                         f"Electron config: {config_str}\n"
                         f"Total electrons: {total}"
                )
            else:
                self.element_info.config(text=f"Electron configuration: {config_str}\nTotal electrons: {total}")
            
            # Update display label
            if hasattr(self, 'element_display'):
                self.element_display.config(text=element)
    
    def _open_periodic_table(self):
        """Open the periodic table window for element selection"""
        if self.periodic_table_window is not None:
            try:
                self.periodic_table_window.show()
                return
            except:
                pass
        
        # Create new periodic table window
        self.periodic_table_window = PeriodicTableWindow(
            parent=self.root,
            on_select_callback=self._on_periodic_table_select
        )
        
        # Select current element
        if self.current_element:
            self.periodic_table_window.select_element(self.current_element)
    
    def _on_periodic_table_select(self, symbol, data):
        """Handle element selection from periodic table"""
        if symbol != self.current_element:
            self.element_var.set(symbol)
            self._on_element_change()
            self._update_isotope_ui()
    
    def _on_view_change(self):
        """Handle view mode change"""
        self.view_mode = self.view_var.get()
    
    def _on_element_change(self, event=None):
        """Handle element selection change"""
        new_element = self.element_var.get()
        if self.bohr_atom and new_element != self.current_element:
            self.current_element = new_element
            glfw.make_context_current(self.win)
            self.bohr_atom.set_element(new_element)
            # Update isotope UI for new element
            self._update_isotope_ui()
        self._update_element_info()
    
    def _update_isotope_ui(self):
        """Update isotope UI when element changes"""
        element = self.element_var.get()
        isotopes = get_isotopes(element)
        
        # Update isotope combobox
        isotope_names = [f"{iso[2]} ({iso[3]:.2f}%)" for iso in isotopes]
        self.isotope_combo['values'] = isotope_names
        
        # Select the most abundant isotope
        if isotopes:
            most_abundant_idx = max(range(len(isotopes)), key=lambda i: isotopes[i][3])
            self.isotope_combo.current(most_abundant_idx)
            
            # Update neutron spinbox
            default_neutrons = isotopes[most_abundant_idx][1]
            self.neutron_var.set(default_neutrons)
        
        # Update isotope info
        self._update_isotope_info()
    
    def _on_isotope_change(self, event=None):
        """Handle isotope selection change"""
        element = self.element_var.get()
        isotopes = get_isotopes(element)
        
        selected_idx = self.isotope_combo.current()
        if 0 <= selected_idx < len(isotopes):
            mass_number, neutrons, name, abundance = isotopes[selected_idx]
            
            # Update neutron spinbox
            self.neutron_var.set(neutrons)
            
            # Update the atom model
            if self.bohr_atom:
                glfw.make_context_current(self.win)
                self.bohr_atom.set_neutrons(neutrons)
            
            # Update isotope info
            self._update_isotope_info()
    
    def _on_neutron_spinbox_change(self, event=None):
        """Handle manual neutron adjustment"""
        try:
            neutrons = int(self.neutron_var.get())
            if neutrons >= 0 and self.bohr_atom:
                glfw.make_context_current(self.win)
                self.bohr_atom.set_neutrons(neutrons)
                self._update_isotope_info()
        except ValueError:
            pass
    
    def _increase_neutrons(self):
        """Increase neutron count by 1"""
        current = self.neutron_var.get()
        self.neutron_var.set(current + 1)
        self._on_neutron_spinbox_change()
    
    def _decrease_neutrons(self):
        """Decrease neutron count by 1"""
        current = self.neutron_var.get()
        if current > 0:
            self.neutron_var.set(current - 1)
            self._on_neutron_spinbox_change()
    
    def _update_isotope_info(self):
        """Update isotope information display"""
        element = self.element_var.get()
        neutrons = self.neutron_var.get()
        
        if element in PERIODIC_TABLE:
            protons = PERIODIC_TABLE[element][0]
            mass_number = protons + neutrons
            
            # Create isotope notation with superscript
            superscripts = {'0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴',
                           '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹'}
            mass_str = ''.join(superscripts.get(d, d) for d in str(mass_number))
            
            # Check stability (very rough approximation)
            n_z_ratio = neutrons / protons if protons > 0 else 0
            stability = "Stable" if 1.0 <= n_z_ratio <= 1.5 or (protons <= 20 and abs(neutrons - protons) <= 2) else "Possibly unstable"
            
            self.isotope_info.config(
                text=f"Notation: {mass_str}{element}\n"
                     f"Mass number (A): {mass_number}\n"
                     f"Protons (Z): {protons} | Neutrons (N): {neutrons}\n"
                     f"Status: {stability}"
            )
    
    def _on_molecule_change(self, event=None):
        """Handle molecule selection change"""
        self.current_molecule = self.molecule_var.get()
        self._update_molecule_info()
    
    def _update_molecule_info(self):
        """Update molecule information label"""
        mol = self.molecule_var.get()
        if mol in MOLECULES:
            mol_data = MOLECULES[mol]
            mol_name = mol_data.get('name', mol)
            num_atoms = len(mol_data['atoms'])
            num_bonds = len(mol_data['bonds'])
            
            # Get unique elements
            elements = set(atom[0] for atom in mol_data['atoms'])
            elements_str = ', '.join(sorted(elements))
            
            self.molecule_info.config(
                text=f"Name: {mol_name}\n"
                     f"Formula: {mol}\n"
                     f"Atoms: {num_atoms} | Bonds: {num_bonds}\n"
                     f"Elements: {elements_str}"
            )
    
    def _on_render_change(self):
        """Handle render mode change"""
        self.render_mode = self.render_var.get()
    
    def _on_animate_change(self):
        """Handle animation toggle"""
        self.animate = self.animate_var.get()
        if self.bohr_atom:
            self.bohr_atom.animate = self.animate
        for mol in self.molecules.values():
            mol.animate = self.animate
    
    def _on_show_name_change(self):
        """Handle show name toggle"""
        self.show_name = self.show_name_var.get()
    
    def _on_panel_close(self):
        """Handle control panel close"""
        self.running = False
        # Close periodic table window if open
        if self.periodic_table_window:
            try:
                self.periodic_table_window.destroy()
            except:
                pass
        self.root.destroy()
    
    def _load_models(self):
        """Load all models"""
        shader_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shaders")
        vert_shader = os.path.join(shader_dir, "shader.vert")
        frag_shader = os.path.join(shader_dir, "shader.frag")
        
        # Create Bohr atom
        self.bohr_atom = BohrAtom(
            vert_shader, frag_shader,
            element=self.current_element,
            nucleus_radius=0.2,
            electron_radius=0.08,
            animate=self.animate
        ).setup()
        
        # Create molecules
        for mol_name in MOLECULES.keys():
            self.molecules[mol_name] = MoleculeFactory.create(
                vert_shader, frag_shader,
                mol_name,
                atom_scale=1.0,
                bond_radius=0.08,
                animate=self.animate
            ).setup()
        
        # Create screen-space name label for bottom-left corner
        self.screen_name_label = ScreenTextLabel(
            vert_shader, frag_shader,
            text=self.current_element,  # Initial text (will update based on view mode)
            color=(1.0, 1.0, 1.0),  # White text
            font_size=48
        ).setup()
    
    def run(self):
        """Main render loop"""
        while not glfw.window_should_close(self.win) and self.running:
            # Calculate delta time
            current_time = glfw.get_time()
            self.delta_time = current_time - self.last_time
            self.last_time = current_time
            
            # Process Tkinter events
            try:
                self.root.update_idletasks()
                self.root.update()
            except tk.TclError:
                break
            
            glfw.poll_events()
            
            # Update animations
            if self.animate:
                if self.view_mode == VIEW_BOHR_ATOM:
                    self.bohr_atom.update(self.delta_time)
                else:
                    if self.current_molecule in self.molecules:
                        self.molecules[self.current_molecule].update(self.delta_time)
            
            # Clear screen
            GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)
            GL.glPolygonMode(GL.GL_FRONT_AND_BACK, GL.GL_FILL)
            
            # Get matrices
            win_size = glfw.get_window_size(self.win)
            view = self.trackball.view_matrix()
            projection = self.trackball.projection_matrix(win_size)
            model = identity()
            
            # Draw current view
            if self.view_mode == VIEW_BOHR_ATOM:
                self.bohr_atom.draw(projection, view, model, self.render_mode)
            else:
                if self.current_molecule in self.molecules:
                    self.molecules[self.current_molecule].draw(
                        projection, view, model, self.render_mode
                    )
            
            # Draw name label at bottom-left corner
            if self.show_name and self.screen_name_label is not None:
                # Update the label text based on current view mode
                if self.view_mode == VIEW_BOHR_ATOM:
                    current_name = self.current_element
                else:
                    current_name = self.current_molecule
                
                # Update text if changed
                if self.screen_name_label.text != current_name:
                    self.screen_name_label.set_text(current_name)
                
                # Draw at bottom-left corner
                self.screen_name_label.draw(win_size[0], win_size[1], x_offset=20, y_offset=20)
            
            glfw.swap_buffers(self.win)
        
        self.cleanup()
    
    def on_key(self, _win, key, _scancode, action, _mods):
        """Handle keyboard input"""
        if action == glfw.PRESS or action == glfw.REPEAT:
            if key == glfw.KEY_ESCAPE or key == glfw.KEY_Q:
                glfw.set_window_should_close(self.win, True)
            
            if key == glfw.KEY_A:
                # Toggle animation
                self.animate = not self.animate
                self.animate_var.set(self.animate)
                self._on_animate_change()
            
            if key == glfw.KEY_1:
                # Switch to Bohr atom view
                self.view_mode = VIEW_BOHR_ATOM
                self.view_var.set(VIEW_BOHR_ATOM)
            
            if key == glfw.KEY_2:
                # Switch to molecule view
                self.view_mode = VIEW_MOLECULE
                self.view_var.set(VIEW_MOLECULE)
            
            if key == glfw.KEY_P:
                # Open periodic table
                self._open_periodic_table()
    
    def on_mouse_move(self, win, xpos, ypos):
        """Handle mouse movement"""
        old = self.mouse
        self.mouse = (xpos, glfw.get_window_size(win)[1] - ypos)
        
        if glfw.get_mouse_button(win, glfw.MOUSE_BUTTON_LEFT):
            self.trackball.drag(old, self.mouse, glfw.get_window_size(win))
        if glfw.get_mouse_button(win, glfw.MOUSE_BUTTON_RIGHT):
            self.trackball.pan(old, self.mouse)
    
    def on_scroll(self, win, _deltax, deltay):
        """Handle scroll wheel"""
        self.trackball.zoom(deltay, glfw.get_window_size(win)[1])
    
    def on_window_close(self, win):
        """Handle window close"""
        self.running = False
    
    def cleanup(self):
        """Cleanup resources"""
        try:
            if self.periodic_table_window:
                self.periodic_table_window.destroy()
        except:
            pass
        try:
            self.root.destroy()
        except:
            pass
