# Assignment 1 Presentation Script
## Computer Graphics Course - Shape Viewer Application

---

## 1. INTRODUCTION (30 seconds)

> "Hello Professor, today I would like to present my Assignment 1 for the Computer Graphics course. I have developed a **Shape Viewer Application** that demonstrates fundamental concepts of computer graphics including 2D/3D geometry rendering, shading models, and interactive camera controls."

---

## 2. TECHNOLOGIES USED (1 minute)

> "For this assignment, I used the following technologies:"

| Technology | Purpose |
|------------|---------|
| **Python 3** | Main programming language |
| **OpenGL 3.3 Core Profile** | Graphics rendering API |
| **GLFW** | Window creation and input handling |
| **Tkinter** | GUI control panel |
| **NumPy** | Mathematical computations and array handling |
| **GLSL (OpenGL Shading Language)** | Vertex and Fragment shaders |

**Reference:** `viewer_gui.py` (Lines 103-113) - OpenGL context configuration
```python
glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, GL.GL_TRUE)
glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
```

---

## 3. PROJECT STRUCTURE (30 seconds)

> "The project consists of 4 main files:"

| File | Description |
|------|-------------|
| `viewer_gui.py` | Main application with GUI and render loop (573 lines) |
| `shapes.py` | All 2D and 3D shape definitions (1105 lines) |
| `shader.vert` | Vertex shader for transformations and lighting (61 lines) |
| `shader.frag` | Fragment shader for per-pixel lighting (44 lines) |

---

## 4. 2D SHAPES IMPLEMENTED (1-2 minutes)

> "I have implemented **9 different 2D shapes**. Let me demonstrate each:"

| Shape | Class Name | File Location |
|-------|------------|---------------|
| **Triangle** | `Triangle2D` | `shapes.py` (Lines 91-109) |
| **Rectangle** | `Rectangle2D` | `shapes.py` (Lines 112-128) |
| **Pentagon** | `Pentagon2D` | `shapes.py` (Lines 131-152) |
| **Hexagon** | `Hexagon2D` | `shapes.py` (Lines 155-176) |
| **Circle** | `Circle2D` | `shapes.py` (Lines 179-199) |
| **Ellipse** | `Ellipse2D` | `shapes.py` (Lines 202-225) |
| **Trapezoid** | `Trapezoid2D` | `shapes.py` (Lines 228-244) |
| **Star (5-pointed)** | `Star2D` | `shapes.py` (Lines 247-271) |
| **Arrow** | `Arrow2D` | `shapes.py` (Lines 274-309) |

### Key Implementation Details:

**1. Vertex Generation using Trigonometry** - `shapes.py` (Lines 133-139)
```python
# Pentagon vertex generation using polar coordinates
for i in range(5):
    angle = math.pi/2 + i * 2 * math.pi / 5  # Start from top
    x = 0.5 * math.cos(angle)
    y = 0.5 * math.sin(angle)
    vertices.append([x, y, 0.0])
```

**2. Rainbow Color Generation** - `shapes.py` (Lines 65-85)
```python
def generate_rainbow_colors(num_vertices):
    """Generate rainbow colors for vertices using HSV to RGB conversion"""
    colors = []
    for i in range(num_vertices):
        hue = i / num_vertices
        h = hue * 6
        # HSV to RGB conversion logic...
```

**3. Triangle Fan Indexing** (for polygons) - `shapes.py` (Lines 149-151)
```python
# Triangle fan from center for pentagon
for i in range(5):
    indices.extend([0, i + 1, (i % 5) + 2 if i < 4 else 1])
```

---

## 5. 3D SHAPES IMPLEMENTED (2-3 minutes)

> "I have implemented **10 different 3D shapes**:"

| Shape | Class Name | File Location |
|-------|------------|---------------|
| **Cube** | `Cube3D` | `shapes.py` (Lines 333-391) |
| **Sphere** | `Sphere3D` | `shapes.py` (Lines 394-435) |
| **Cylinder** | `Cylinder3D` | `shapes.py` (Lines 438-498) |
| **Cone** | `Cone3D` | `shapes.py` (Lines 501-554) |
| **Truncated Cone** | `TruncatedCone3D` | `shapes.py` (Lines 557-628) |
| **Tetrahedron** | `Tetrahedron3D` | `shapes.py` (Lines 631-684) |
| **Torus (Donut)** | `Torus3D` | `shapes.py` (Lines 687-731) |
| **Triangular Prism** | `Prism3D` | `shapes.py` (Lines 734-800) |
| **Math Surface z=f(x,y)** | `MathSurface3D` | `shapes.py` (Lines 803-899) |
| **OBJ Model Import** | `OBJModel3D` | `shapes.py` (Lines 990-1105) |

### Key Implementation Details:

**1. Sphere using Spherical Coordinates** - `shapes.py` (Lines 403-423)
```python
for i in range(stacks + 1):
    stack_angle = math.pi / 2 - i * math.pi / stacks  # from pi/2 to -pi/2
    xy = radius * math.cos(stack_angle)
    z = radius * math.sin(stack_angle)
    
    for j in range(sectors + 1):
        sector_angle = j * 2 * math.pi / sectors  # from 0 to 2pi
        x = xy * math.cos(sector_angle)
        y = xy * math.sin(sector_angle)
```

**2. Torus Parametric Surface** - `shapes.py` (Lines 700-715)
```python
# Torus: (R + r*cos(v)) * cos(u), r*sin(v), (R + r*cos(v)) * sin(u)
x = (major_radius + minor_radius * cos_minor) * cos_major
y = minor_radius * sin_minor
z = (major_radius + minor_radius * cos_minor) * sin_major
```

**3. Normal Calculation for Proper Lighting** - `shapes.py` (Lines 662-672)
```python
# Cross product for face normal
edge1 = [v_b[i] - v_a[i] for i in range(3)]
edge2 = [v_c[i] - v_a[i] for i in range(3)]
normal = [
    edge1[1] * edge2[2] - edge1[2] * edge2[1],
    edge1[2] * edge2[0] - edge1[0] * edge2[2],
    edge1[0] * edge2[1] - edge1[1] * edge2[0]
]
```

**4. Mathematical Surface with Dynamic Function** - `shapes.py` (Lines 839-851)
```python
# Safe evaluation environment for user-defined functions
safe_dict = {
    'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
    'sqrt': lambda x: math.sqrt(max(0, x)),
    'exp': math.exp, 'log': lambda x: math.log(max(0.0001, x)),
    'abs': abs, 'pi': math.pi, 'e': math.e
}
# User can input: sin(sqrt(x*x + y*y))*0.5
```

**5. OBJ File Parser** - `shapes.py` (Lines 1023-1052)
```python
# Parse OBJ file format
if parts[0] == 'v':     # Vertex position
    vertices.append([float(parts[1]), float(parts[2]), float(parts[3])])
elif parts[0] == 'vn':  # Vertex normal
    normals.append([float(parts[1]), float(parts[2]), float(parts[3])])
elif parts[0] == 'f':   # Face definition
    # Parse face indices (v/vt/vn format)
```

---

## 6. SHADING MODELS (2 minutes)

> "I have implemented **4 rendering modes**:"

| Mode | Description | Implementation Location |
|------|-------------|------------------------|
| **Flat Shading** | Single color, no lighting | `shader.vert` (Lines 33-35), `shader.frag` (Lines 38-40) |
| **Gouraud Shading** | Per-vertex lighting, interpolated | `shader.vert` (Lines 36-50) |
| **Phong Shading** | Per-pixel lighting, smoothest | `shader.frag` (Lines 21-36) |
| **Wireframe** | Edge-only rendering | `viewer_gui.py` (Lines 484-488) |

### Shader Implementation:

**Vertex Shader - Gouraud Shading** - `shader.vert` (Lines 36-50)
```glsl
// Gouraud shading - compute lighting per vertex
vec3 N = normalize(normal_interp);
vec3 L = normalize(light_pos - vert_pos);
vec3 V = normalize(-vert_pos);
vec3 R = reflect(-L, N);

float diff = max(dot(N, L), 0.0);
float spec = pow(max(dot(R, V), 0.0), shininess);

vec3 ambient = 0.2 * color;
vec3 diffuse = diff * color;
vec3 specular = spec * vec3(1.0, 1.0, 1.0);

frag_color = ambient + diffuse + 0.3 * specular;
```

**Fragment Shader - Phong Shading** - `shader.frag` (Lines 21-36)
```glsl
// Phong shading - compute lighting per fragment
vec3 N = normalize(normal_interp);
vec3 L = normalize(light_pos - vert_pos);
vec3 V = normalize(-vert_pos);
vec3 R = reflect(-L, N);

float diff = max(dot(N, L), 0.0);
float spec = pow(max(dot(R, V), 0.0), shininess);

vec3 ambient = 0.2 * color_interp;
vec3 diffuse = diff * color_interp;
vec3 specular = spec * vec3(1.0, 1.0, 1.0);

vec3 final_color = ambient + diffuse + 0.3 * specular;
```

---

## 7. INTERACTIVE FEATURES (1 minute)

> "The application includes several interactive features:"

### Camera Controls (Trackball)
**Reference:** `viewer_gui.py` (Lines 519-533)

| Control | Action |
|---------|--------|
| Left-click + Drag | Rotate camera |
| Right-click + Drag | Pan camera |
| Scroll wheel | Zoom in/out |

```python
def on_mouse_move(self, win, xpos, ypos):
    if glfw.get_mouse_button(win, glfw.MOUSE_BUTTON_LEFT):
        self.trackball.drag(old, self.mouse, glfw.get_window_size(win))
    if glfw.get_mouse_button(win, glfw.MOUSE_BUTTON_RIGHT):
        self.trackball.pan(old, self.mouse)
```

### GUI Control Panel
**Reference:** `viewer_gui.py` (Lines 168-295)

- Shape selection (2D and 3D)
- Render mode switching
- Color picker for Flat shading
- Math function input for parametric surface
- OBJ file loader

---

## 8. BASE SHAPE ARCHITECTURE (1 minute)

> "I designed a clean object-oriented architecture with a `BaseShape` class:"

**Reference:** `shapes.py` (Lines 9-60)

```python
class BaseShape:
    """Base class for all shapes"""
    def __init__(self, vert_shader, frag_shader):
        self.vao = VAO()                        # Vertex Array Object
        self.shader = Shader(vert_shader, frag_shader)  # Shader program
        self.uma = UManager(self.shader)        # Uniform manager
        
    def setup(self):
        # Setup VBOs for vertices, colors, normals
        self.vao.add_vbo(0, self.vertices, ncomponents=3)
        self.vao.add_vbo(1, self.colors, ncomponents=3)
        self.vao.add_vbo(2, self.normals, ncomponents=3)
        self.vao.add_ebo(self.indices)
        
    def draw(self, projection, view, model, render_mode, flat_color):
        # Upload uniforms and draw
        GL.glDrawElements(GL.GL_TRIANGLES, len(self.indices), GL.GL_UNSIGNED_INT, None)
```

---

## 9. MAIN RENDER LOOP (30 seconds)

**Reference:** `viewer_gui.py` (Lines 463-502)

```python
def run(self):
    while not glfw.window_should_close(self.win) and self.running:
        # Process Tkinter events
        self.root.update_idletasks()
        self.root.update()
        
        # Clear buffers
        GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)
        
        # Calculate view and projection matrices
        view = self.trackball.view_matrix()
        projection = self.trackball.projection_matrix(win_size)
        
        # Draw current shape
        self.shapes[self.current_shape].draw(projection, view, None, 
                                              self.render_mode, flat_color)
        
        # Swap buffers
        glfw.swap_buffers(self.win)
```

---

## 10. DEMONSTRATION

> "Now let me demonstrate the application:"

1. **Run the program:** `python viewer_gui.py`
2. **Show 2D shapes:** Triangle, Circle, Star
3. **Show 3D shapes:** Sphere, Torus, Cube
4. **Switch rendering modes:** Flat → Gouraud → Phong → Wireframe
5. **Interact with camera:** Rotate, Pan, Zoom
6. **Show Math Surface:** Change function to `cos(x)*cos(y)*0.5`
7. **Load OBJ file** (if available)

---

## 11. SUMMARY

> "In summary, for Assignment 1, I have successfully implemented:"

- ✅ **9 different 2D shapes** using vertex generation algorithms
- ✅ **10 different 3D shapes** including parametric surfaces
- ✅ **4 rendering/shading modes** (Flat, Gouraud, Phong, Wireframe)
- ✅ **Interactive camera controls** using Trackball
- ✅ **GUI control panel** with Tkinter
- ✅ **OBJ file import** capability
- ✅ **Dynamic mathematical surface** with user-defined functions
- ✅ **Clean OOP architecture** with BaseShape inheritance

> "Thank you for your attention. Do you have any questions?"

---

## FILE SUMMARY

| File | Lines | Key Content |
|------|-------|-------------|
| `shapes.py` | 1105 | All shape classes, geometry generation |
| `viewer_gui.py` | 573 | Main app, GUI, render loop |
| `shader.vert` | 61 | Vertex transformations, Gouraud lighting |
| `shader.frag` | 44 | Phong lighting, color output |

---

## HOW TO RUN

```bash
cd assignment_1
python viewer_gui.py
```

**Requirements:**
- Python 3.x
- PyOpenGL
- GLFW (glfw-cffi)
- NumPy
- Tkinter (included with Python)
