# Computer Graphics Assignments

This repository contains computer graphics coursework built with Python,
OpenGL, and GLSL. It currently includes two main projects in `assignment_1`:

- `part_1`: Shape Viewer for 2D/3D shapes and shaders.
- `part_2`: Atom & Molecule Viewer with Bohr atom and ball-and-stick molecule
    visualizations.

## 1. System Requirements

- Windows 10/11 and Python 3.10 or later.
- A GPU and driver supporting OpenGL 3.3 Core Profile.
- Tkinter, usually included with the Windows Python installer.
- A normal desktop session, because the application creates GLFW and Tkinter
    windows.

Check the Python installation:

```powershell
python --version
```

## 2. Installation

Open PowerShell in the repository root:

```powershell
cd C:\Users\Harry\computer_graphics
python -m pip install glfw PyOpenGL numpy
```

The command above installs the minimum runtime dependencies verified for Part
2. The `requirements.txt` file contains the full original Conda environment;
some `file:///C:/miniconda3/...` entries are machine-specific paths and may
not install on another computer.

## 3. Running the Applications

Run all commands below from the repository root.

### Part 1 - Shape Viewer

```powershell
python assignment_1/part_1/viewer_gui.py
```

### Part 2 - Atom & Molecule Viewer

```powershell
python assignment_1/part_2/main.py
```

The application opens two windows:

1. **Control Panel - Assignment 2**: select view mode, elements, molecules,
   shading, and animation.
2. **Atom & Molecule Viewer - Assignment 2**: display the OpenGL 3D scene.

The following screenshot was captured directly from the viewer while showing a
carbon atom:

![Atom and Molecule Viewer - carbon Bohr model](docs/images/atom-viewer.png)

The control panel supports element, isotope, and neutron selection:

![Control Panel - element and isotope selection](docs/images/control-panel.png)

## 4. Part 2 User Guide

### 4.1. View a Bohr Atom

1. Start the application with the Part 2 command above.
2. In **View Mode**, select **Bohr Atom Model**.
3. In **Select Element**, choose an element such as `C`, `H`, `O`, or `N`.
4. Select **Open Periodic Table** to choose from all 118 elements.
5. Choose an isotope and adjust the `neutrons` value when needed.
6. Observe the electrons orbiting the K, L, M, and other shells in the
   OpenGL window.

The interface displays the element name, atomic number `Z`, electron
configuration, total electrons, isotope, mass number, and stability status.

### 4.2. View a Molecule

1. In **View Mode**, select **Molecule (Ball-and-Stick)**.
2. In **Molecule Settings**, choose an available molecule: `H2O`, `CO2`,
   `CH4`, or `NH3`.
3. Toggle **Enable Animation** to view molecular vibration.
4. Use the mouse to rotate, zoom, and pan the model.

### 4.3. Rendering Modes

The **Rendering Mode** section provides:

| Mode | Description |
| --- | --- |
| Flat Color | Flat color without detailed lighting |
| Gouraud Shading | Lighting calculated at vertices and interpolated across surfaces |
| Phong Shading | Lighting calculated per pixel for smoother results |

### 4.4. Quick Controls

| Action | Function |
| --- | --- |
| Left-click + drag | Rotate the camera with the trackball |
| Right-click + drag | Pan the model |
| Mouse wheel | Zoom in or out |
| `A` | Toggle animation |
| `1` | Switch to Bohr Atom Model |
| `2` | Switch to Molecule mode |
| `P` | Open the Periodic Table |
| `Q` or `ESC` | Close the viewer |

The **Show Name** checkbox displays or hides the current element or molecule
name in the lower-left corner of the OpenGL window.

## 5. Project Structure

```text
computer_graphics/
|-- readme.md
|-- requirements.txt
|-- libs/                         # Shared libraries
`-- assignment_1/
    |-- part_1/
    |   |-- viewer_gui.py       # Interactive shape viewer
    |   |-- shapes.py           # 2D/3D shape definitions
    |   `-- shader.vert/frag    # GLSL shaders for Part 1
    `-- part_2/
        |-- main.py             # Entry point
        |-- viewer.py           # GLFW viewer and Tkinter panel
        |-- config/             # Element, molecule, and periodic table data
        |-- models/             # BohrAtom, Molecule, and 3D primitives
        `-- shaders/            # Object and text shaders
```

## 6. Troubleshooting

### `ModuleNotFoundError: No module named 'glfw'`

Run the minimum installation command again:

```powershell
python -m pip install glfw PyOpenGL numpy
```

If multiple Python installations are available, use the same executable for
both pip and the application:

```powershell
python -m pip install glfw PyOpenGL numpy
python assignment_1/part_2/main.py
```

### `Failed to initialize GLFW` or `Failed to create GLFW window`

Check the GPU driver, run the application in a normal Windows desktop session,
and make sure it is not running in a display-less environment. The viewer
requires OpenGL 3.3 Core Profile.

### Only the control panel is visible

Find **Atom & Molecule Viewer - Assignment 2** on the taskbar or use Alt+Tab
to switch to the OpenGL window. The application creates separate Tkinter and
OpenGL windows.

### The application does not close correctly

Close the viewer with `Q` or `ESC` so the GLFW loop can shut down cleanly.

## 7. Technologies

- Python 3
- OpenGL 3.3 Core Profile
- GLFW: window creation and input handling
- Tkinter: control panel and periodic table
- NumPy: vector, matrix, and transform calculations
- GLSL: vertex shaders, fragment shaders, and shading models