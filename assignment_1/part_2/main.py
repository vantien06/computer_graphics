"""
Assignment 2: Visualization of Atoms and Molecules
Main entry point
"""

import glfw
from viewer import AtomMoleculeViewer


def main():
    """Main entry point"""
    print("=" * 50)
    print("Assignment 2: Atom & Molecule Visualization")
    print("=" * 50)
    print()
    print("Features:")
    print("- Bohr Atom Model: View electrons orbiting nucleus")
    print("- Molecule View: Ball-and-stick model (H2O, CO2, CH4, NH3)")
    print("- Multiple rendering modes: Flat, Gouraud, Phong")
    print("- Animation: Electron orbits and molecular vibration")
    print()
    print("Starting viewer...")
    print()
    
    try:
        viewer = AtomMoleculeViewer()
        viewer.run()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        glfw.terminate()


if __name__ == '__main__':
    main()
