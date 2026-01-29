import numpy as np
import OpenGL.GL as GL
import glfw
from libs.shader import Shader
from libs.buffer import VAO, UManager
import math


def generate_2d_texcoords_from_vertices(vertices, center_offset=0.5):
    """Generate texture coordinates from normalized vertex positions for 2D shapes"""
    texcoords = []
    for v in vertices:
        # Map vertex x, y from [-0.5, 0.5] to [0, 1]
        u = v[0] + center_offset
        vt = v[1] + center_offset
        texcoords.append([u, vt])
    return np.array(texcoords, dtype=np.float32)


class BaseShape:
    """Base class for all shapes"""
    def __init__(self, vert_shader, frag_shader):
        self.vao = VAO()
        self.shader = Shader(vert_shader, frag_shader)
        self.uma = UManager(self.shader)
        self.flat_color = np.array([0.8, 0.2, 0.2], dtype=np.float32)
        self.vertices = None
        self.colors = None
        self.normals = None
        self.indices = None
        self.texcoords = None
        self.texture_loaded = False
    
    def setup(self):
        self.vao.add_vbo(0, self.vertices, ncomponents=3, stride=0, offset=None)
        self.vao.add_vbo(1, self.colors, ncomponents=3, stride=0, offset=None)
        self.vao.add_vbo(2, self.normals, ncomponents=3, stride=0, offset=None)
        
        # Add texture coordinates if available
        if self.texcoords is not None:
            self.vao.add_vbo(3, self.texcoords, ncomponents=2, stride=0, offset=None)
        else:
            # Generate default texcoords from vertices
            default_texcoords = generate_2d_texcoords_from_vertices(self.vertices)
            self.texcoords = default_texcoords
            self.vao.add_vbo(3, self.texcoords, ncomponents=2, stride=0, offset=None)
        
        self.vao.add_ebo(self.indices)
        
        # Setup Phong lighting parameters
        I_light = np.array([
            [0.9, 0.4, 0.6],
            [0.9, 0.4, 0.6],
            [0.9, 0.4, 0.6],
        ], dtype=np.float32)
        
        K_materials = np.array([
            [0.6, 0.4, 0.7],
            [0.6, 0.4, 0.7],
            [0.6, 0.4, 0.7],
        ], dtype=np.float32)
        
        self.uma.upload_uniform_matrix3fv(I_light, 'I_light', False)
        self.uma.upload_uniform_matrix3fv(K_materials, 'K_materials', False)
        self.uma.upload_uniform_scalar1f(100.0, 'shininess')
        self.uma.upload_uniform_vector3fv(np.array([0, 0, 3], dtype=np.float32), 'light_pos')
        
        return self
    
    def load_texture(self, texture_file):
        """Load a texture from file"""
        try:
            self.uma.setup_texture('texture_diffuse', texture_file)
            self.texture_loaded = True
            print(f"Texture loaded successfully: {texture_file}")
        except Exception as e:
            print(f"Failed to load texture: {e}")
            self.texture_loaded = False
    
    def draw(self, projection, view, model, render_mode=0, flat_color=None):
        GL.glUseProgram(self.shader.render_idx)
        modelview = view
        
        self.uma.upload_uniform_matrix4fv(projection, 'projection', True)
        self.uma.upload_uniform_matrix4fv(modelview, 'modelview', True)
        self.uma.upload_uniform_scalar1i(render_mode, 'mode')
        
        if flat_color is not None:
            self.uma.upload_uniform_vector3fv(flat_color, 'flat_color')
        else:
            self.uma.upload_uniform_vector3fv(self.flat_color, 'flat_color')
        
        # Activate texture if in texture mode
        if render_mode == 4 and self.texture_loaded:
            for loc, tex_info in self.uma.textures.items():
                GL.glActiveTexture(GL.GL_TEXTURE0 + loc)
                GL.glBindTexture(GL.GL_TEXTURE_2D, tex_info["id"])
        
        self.vao.activate()
        GL.glDrawElements(GL.GL_TRIANGLES, len(self.indices), GL.GL_UNSIGNED_INT, None)
        self.vao.deactivate()


def generate_2d_normals(num_vertices):
    """Generate normals pointing towards viewer for 2D shapes"""
    return np.array([[0.0, 0.0, 1.0]] * num_vertices, dtype=np.float32)


def generate_rainbow_colors(num_vertices):
    """Generate rainbow colors for vertices"""
    colors = []
    for i in range(num_vertices):
        hue = i / num_vertices
        # HSV to RGB conversion
        h = hue * 6
        x = 1 - abs(h % 2 - 1)
        if h < 1:
            rgb = [1, x, 0]
        elif h < 2:
            rgb = [x, 1, 0]
        elif h < 3:
            rgb = [0, 1, x]
        elif h < 4:
            rgb = [0, x, 1]
        elif h < 5:
            rgb = [x, 0, 1]
        else:
            rgb = [1, 0, x]
        colors.append(rgb)
    return np.array(colors, dtype=np.float32)


class Triangle2D(BaseShape):
    """2D Triangle shape"""
    def __init__(self, vert_shader, frag_shader):
        super().__init__(vert_shader, frag_shader)
        # Triangle vertices (2D, but we use 3D coords with z=0)
        self.vertices = np.array([
            [0.0, 0.5, 0.0],    # Top
            [-0.5, -0.5, 0.0],  # Bottom left
            [0.5, -0.5, 0.0],   # Bottom right
        ], dtype=np.float32)
        
        # Colors for each vertex (RGB)
        self.colors = np.array([
            [1.0, 0.0, 0.0],  # Red
            [0.0, 1.0, 0.0],  # Green
            [0.0, 0.0, 1.0],  # Blue
        ], dtype=np.float32)
        
        # Normals (pointing towards viewer for 2D)
        self.normals = generate_2d_normals(3)
        
        # Indices for drawing
        self.indices = np.array([0, 1, 2], dtype=np.uint32)


class Rectangle2D(BaseShape):
    """2D Rectangle shape"""
    def __init__(self, vert_shader, frag_shader):
        super().__init__(vert_shader, frag_shader)
        self.vertices = np.array([
            [-0.6, -0.4, 0.0],  # Bottom left
            [ 0.6, -0.4, 0.0],  # Bottom right
            [ 0.6,  0.4, 0.0],  # Top right
            [-0.6,  0.4, 0.0],  # Top left
        ], dtype=np.float32)
        
        self.colors = np.array([
            [1.0, 0.0, 0.0],  # Red
            [0.0, 1.0, 0.0],  # Green
            [0.0, 0.0, 1.0],  # Blue
            [1.0, 1.0, 0.0],  # Yellow
        ], dtype=np.float32)
        
        self.normals = generate_2d_normals(4)
        self.indices = np.array([0, 1, 2, 2, 3, 0], dtype=np.uint32)


class Pentagon2D(BaseShape):
    """2D Pentagon shape (5 sides)"""
    def __init__(self, vert_shader, frag_shader):
        super().__init__(vert_shader, frag_shader)
        # Generate pentagon vertices
        vertices = [[0.0, 0.0, 0.0]]  # Center
        for i in range(5):
            angle = math.pi/2 + i * 2 * math.pi / 5  # Start from top
            x = 0.5 * math.cos(angle)
            y = 0.5 * math.sin(angle)
            vertices.append([x, y, 0.0])
        
        self.vertices = np.array(vertices, dtype=np.float32)
        self.colors = generate_rainbow_colors(6)
        self.colors[0] = [1.0, 1.0, 1.0]  # White center
        self.normals = generate_2d_normals(6)
        
        # Triangle fan from center
        indices = []
        for i in range(5):
            indices.extend([0, i + 1, (i % 5) + 2 if i < 4 else 1])
        self.indices = np.array(indices, dtype=np.uint32)


class Hexagon2D(BaseShape):
    """2D Regular Hexagon shape (6 sides)"""
    def __init__(self, vert_shader, frag_shader):
        super().__init__(vert_shader, frag_shader)
        # Generate hexagon vertices
        vertices = [[0.0, 0.0, 0.0]]  # Center
        for i in range(6):
            angle = i * 2 * math.pi / 6
            x = 0.5 * math.cos(angle)
            y = 0.5 * math.sin(angle)
            vertices.append([x, y, 0.0])
        
        self.vertices = np.array(vertices, dtype=np.float32)
        self.colors = generate_rainbow_colors(7)
        self.colors[0] = [1.0, 1.0, 1.0]  # White center
        self.normals = generate_2d_normals(7)
        
        # Triangle fan from center
        indices = []
        for i in range(6):
            indices.extend([0, i + 1, (i % 6) + 2 if i < 5 else 1])
        self.indices = np.array(indices, dtype=np.uint32)


class Circle2D(BaseShape):
    """2D Circle shape"""
    def __init__(self, vert_shader, frag_shader, segments=32):
        super().__init__(vert_shader, frag_shader)
        # Generate circle vertices
        vertices = [[0.0, 0.0, 0.0]]  # Center
        for i in range(segments):
            angle = i * 2 * math.pi / segments
            x = 0.5 * math.cos(angle)
            y = 0.5 * math.sin(angle)
            vertices.append([x, y, 0.0])
        
        self.vertices = np.array(vertices, dtype=np.float32)
        self.colors = generate_rainbow_colors(segments + 1)
        self.colors[0] = [1.0, 1.0, 1.0]  # White center
        self.normals = generate_2d_normals(segments + 1)
        
        # Triangle fan from center
        indices = []
        for i in range(segments):
            next_i = (i % segments) + 2 if i < segments - 1 else 1
            indices.extend([0, i + 1, next_i])
        self.indices = np.array(indices, dtype=np.uint32)


class Ellipse2D(BaseShape):
    """2D Ellipse shape"""
    def __init__(self, vert_shader, frag_shader, segments=32):
        super().__init__(vert_shader, frag_shader)
        a = 0.6  # Semi-major axis
        b = 0.3  # Semi-minor axis
        
        # Generate ellipse vertices
        vertices = [[0.0, 0.0, 0.0]]  # Center
        for i in range(segments):
            angle = i * 2 * math.pi / segments
            x = a * math.cos(angle)
            y = b * math.sin(angle)
            vertices.append([x, y, 0.0])
        
        self.vertices = np.array(vertices, dtype=np.float32)
        self.colors = generate_rainbow_colors(segments + 1)
        self.colors[0] = [1.0, 1.0, 1.0]  # White center
        self.normals = generate_2d_normals(segments + 1)
        
        # Triangle fan from center
        indices = []
        for i in range(segments):
            next_i = (i % segments) + 2 if i < segments - 1 else 1
            indices.extend([0, i + 1, next_i])
        self.indices = np.array(indices, dtype=np.uint32)


class Trapezoid2D(BaseShape):
    """2D Trapezoid shape"""
    def __init__(self, vert_shader, frag_shader):
        super().__init__(vert_shader, frag_shader)
        self.vertices = np.array([
            [-0.6, -0.4, 0.0],  # Bottom left
            [ 0.6, -0.4, 0.0],  # Bottom right
            [ 0.4,  0.4, 0.0],  # Top right
            [-0.4,  0.4, 0.0],  # Top left
        ], dtype=np.float32)
        
        self.colors = np.array([
            [1.0, 0.0, 0.0],  # Red
            [0.0, 1.0, 0.0],  # Green
            [0.0, 0.0, 1.0],  # Blue
            [1.0, 1.0, 0.0],  # Yellow
        ], dtype=np.float32)
        
        self.normals = generate_2d_normals(4)
        self.indices = np.array([0, 1, 2, 2, 3, 0], dtype=np.uint32)


class Star2D(BaseShape):
    """2D Star shape (5-pointed)"""
    def __init__(self, vert_shader, frag_shader):
        super().__init__(vert_shader, frag_shader)
        outer_radius = 0.5
        inner_radius = 0.2
        
        # Generate star vertices
        vertices = [[0.0, 0.0, 0.0]]  # Center
        for i in range(10):
            angle = math.pi/2 + i * math.pi / 5  # Start from top
            radius = outer_radius if i % 2 == 0 else inner_radius
            x = radius * math.cos(angle)
            y = radius * math.sin(angle)
            vertices.append([x, y, 0.0])
        
        self.vertices = np.array(vertices, dtype=np.float32)
        self.colors = generate_rainbow_colors(11)
        self.colors[0] = [1.0, 1.0, 0.0]  # Yellow center
        self.normals = generate_2d_normals(11)
        
        # Triangle fan from center
        indices = []
        for i in range(10):
            next_i = (i % 10) + 2 if i < 9 else 1
            indices.extend([0, i + 1, next_i])
        self.indices = np.array(indices, dtype=np.uint32)


class Arrow2D(BaseShape):
    """2D Arrow shape"""
    def __init__(self, vert_shader, frag_shader):
        super().__init__(vert_shader, frag_shader)
        # Arrow pointing right
        self.vertices = np.array([
            # Arrow head (triangle)
            [ 0.5,  0.0, 0.0],   # Tip (0)
            [ 0.1,  0.3, 0.0],   # Top (1)
            [ 0.1, -0.3, 0.0],   # Bottom (2)
            # Arrow body (rectangle)
            [ 0.1,  0.15, 0.0],  # Top right (3)
            [-0.5,  0.15, 0.0],  # Top left (4)
            [-0.5, -0.15, 0.0],  # Bottom left (5)
            [ 0.1, -0.15, 0.0],  # Bottom right (6)
        ], dtype=np.float32)
        
        self.colors = np.array([
            [1.0, 0.0, 0.0],  # Red tip
            [1.0, 0.5, 0.0],  # Orange
            [1.0, 0.5, 0.0],  # Orange
            [0.0, 0.8, 0.0],  # Green
            [0.0, 0.5, 0.0],  # Dark green
            [0.0, 0.5, 0.0],  # Dark green
            [0.0, 0.8, 0.0],  # Green
        ], dtype=np.float32)
        
        self.normals = generate_2d_normals(7)
        
        # Triangles: head + body
        self.indices = np.array([
            0, 1, 2,           # Arrow head
            3, 4, 5, 5, 6, 3,  # Arrow body
        ], dtype=np.uint32)


# ============== 3D SHAPES ==============

class Cube3D(BaseShape):
    """3D Cube shape"""
    def __init__(self, vert_shader, frag_shader):
        super().__init__(vert_shader, frag_shader)
        
        # Expanded vertices for proper normals (6 faces * 4 vertices = 24 vertices)
        self.vertices = np.array([
            # Front face (z = 0.5)
            [-0.5, -0.5,  0.5], [ 0.5, -0.5,  0.5], [ 0.5,  0.5,  0.5], [-0.5,  0.5,  0.5],
            # Back face (z = -0.5)
            [ 0.5, -0.5, -0.5], [-0.5, -0.5, -0.5], [-0.5,  0.5, -0.5], [ 0.5,  0.5, -0.5],
            # Top face (y = 0.5)
            [-0.5,  0.5,  0.5], [ 0.5,  0.5,  0.5], [ 0.5,  0.5, -0.5], [-0.5,  0.5, -0.5],
            # Bottom face (y = -0.5)
            [-0.5, -0.5, -0.5], [ 0.5, -0.5, -0.5], [ 0.5, -0.5,  0.5], [-0.5, -0.5,  0.5],
            # Right face (x = 0.5)
            [ 0.5, -0.5,  0.5], [ 0.5, -0.5, -0.5], [ 0.5,  0.5, -0.5], [ 0.5,  0.5,  0.5],
            # Left face (x = -0.5)
            [-0.5, -0.5, -0.5], [-0.5, -0.5,  0.5], [-0.5,  0.5,  0.5], [-0.5,  0.5, -0.5],
        ], dtype=np.float32)
        
        # Colors for each vertex
        self.colors = np.array([
            # Front face - Red
            [1.0, 0.0, 0.0], [1.0, 0.0, 0.0], [1.0, 0.0, 0.0], [1.0, 0.0, 0.0],
            # Back face - Green
            [0.0, 1.0, 0.0], [0.0, 1.0, 0.0], [0.0, 1.0, 0.0], [0.0, 1.0, 0.0],
            # Top face - Blue
            [0.0, 0.0, 1.0], [0.0, 0.0, 1.0], [0.0, 0.0, 1.0], [0.0, 0.0, 1.0],
            # Bottom face - Yellow
            [1.0, 1.0, 0.0], [1.0, 1.0, 0.0], [1.0, 1.0, 0.0], [1.0, 1.0, 0.0],
            # Right face - Magenta
            [1.0, 0.0, 1.0], [1.0, 0.0, 1.0], [1.0, 0.0, 1.0], [1.0, 0.0, 1.0],
            # Left face - Cyan
            [0.0, 1.0, 1.0], [0.0, 1.0, 1.0], [0.0, 1.0, 1.0], [0.0, 1.0, 1.0],
        ], dtype=np.float32)
        
        # Normals for each face
        self.normals = np.array([
            # Front face
            [0.0, 0.0, 1.0], [0.0, 0.0, 1.0], [0.0, 0.0, 1.0], [0.0, 0.0, 1.0],
            # Back face
            [0.0, 0.0, -1.0], [0.0, 0.0, -1.0], [0.0, 0.0, -1.0], [0.0, 0.0, -1.0],
            # Top face
            [0.0, 1.0, 0.0], [0.0, 1.0, 0.0], [0.0, 1.0, 0.0], [0.0, 1.0, 0.0],
            # Bottom face
            [0.0, -1.0, 0.0], [0.0, -1.0, 0.0], [0.0, -1.0, 0.0], [0.0, -1.0, 0.0],
            # Right face
            [1.0, 0.0, 0.0], [1.0, 0.0, 0.0], [1.0, 0.0, 0.0], [1.0, 0.0, 0.0],
            # Left face
            [-1.0, 0.0, 0.0], [-1.0, 0.0, 0.0], [-1.0, 0.0, 0.0], [-1.0, 0.0, 0.0],
        ], dtype=np.float32)
        
        # Texture coordinates for each face (same pattern for each face)
        face_texcoords = [[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]]
        self.texcoords = np.array(face_texcoords * 6, dtype=np.float32)
        
        # Indices for drawing (6 faces * 2 triangles * 3 vertices = 36 indices)
        self.indices = np.array([
            0, 1, 2, 2, 3, 0,       # Front
            4, 5, 6, 6, 7, 4,       # Back
            8, 9, 10, 10, 11, 8,    # Top
            12, 13, 14, 14, 15, 12, # Bottom
            16, 17, 18, 18, 19, 16, # Right
            20, 21, 22, 22, 23, 20, # Left
        ], dtype=np.uint32)
        
        self.flat_color = np.array([0.2, 0.6, 0.8], dtype=np.float32)


class Sphere3D(BaseShape):
    """3D Sphere shape"""
    def __init__(self, vert_shader, frag_shader, stacks=20, sectors=20, radius=0.5):
        super().__init__(vert_shader, frag_shader)
        
        vertices = []
        normals = []
        colors = []
        texcoords = []
        indices = []
        
        for i in range(stacks + 1):
            stack_angle = math.pi / 2 - i * math.pi / stacks  # from pi/2 to -pi/2
            xy = radius * math.cos(stack_angle)
            z = radius * math.sin(stack_angle)
            
            for j in range(sectors + 1):
                sector_angle = j * 2 * math.pi / sectors  # from 0 to 2pi
                
                x = xy * math.cos(sector_angle)
                y = xy * math.sin(sector_angle)
                vertices.append([x, y, z])
                
                # Normalized normal
                nx, ny, nz = x / radius, y / radius, z / radius
                normals.append([nx, ny, nz])
                
                # Color based on position
                colors.append([(nx + 1) / 2, (ny + 1) / 2, (nz + 1) / 2])
                
                # Texture coordinates (spherical mapping)
                u = j / sectors
                v = i / stacks
                texcoords.append([u, v])
        
        # Generate indices
        for i in range(stacks):
            k1 = i * (sectors + 1)
            k2 = k1 + sectors + 1
            
            for j in range(sectors):
                if i != 0:
                    indices.extend([k1, k2, k1 + 1])
                if i != stacks - 1:
                    indices.extend([k1 + 1, k2, k2 + 1])
                k1 += 1
                k2 += 1
        
        self.vertices = np.array(vertices, dtype=np.float32)
        self.normals = np.array(normals, dtype=np.float32)
        self.colors = np.array(colors, dtype=np.float32)
        self.texcoords = np.array(texcoords, dtype=np.float32)
        self.indices = np.array(indices, dtype=np.uint32)
        self.flat_color = np.array([0.2, 0.8, 0.4], dtype=np.float32)


class Cylinder3D(BaseShape):
    """3D Cylinder shape"""
    def __init__(self, vert_shader, frag_shader, sectors=32, height=1.0, radius=0.3):
        super().__init__(vert_shader, frag_shader)
        
        vertices = []
        normals = []
        colors = []
        texcoords = []
        indices = []
        
        half_height = height / 2
        
        # Side vertices
        for i in range(2):  # bottom and top rings
            y = -half_height + i * height
            for j in range(sectors + 1):
                angle = j * 2 * math.pi / sectors
                x = radius * math.cos(angle)
                z = radius * math.sin(angle)
                vertices.append([x, y, z])
                normals.append([math.cos(angle), 0, math.sin(angle)])
                colors.append([(math.cos(angle) + 1) / 2, (i + 0.5) / 1.5, (math.sin(angle) + 1) / 2])
                # Texture coordinates for cylinder side
                texcoords.append([j / sectors, i])
        
        # Side indices
        for j in range(sectors):
            k1 = j
            k2 = j + sectors + 1
            indices.extend([k1, k2, k1 + 1])
            indices.extend([k1 + 1, k2, k2 + 1])
        
        # Top cap
        top_center_idx = len(vertices)
        vertices.append([0, half_height, 0])
        normals.append([0, 1, 0])
        colors.append([0.8, 0.8, 0.2])
        texcoords.append([0.5, 0.5])
        
        for j in range(sectors + 1):
            angle = j * 2 * math.pi / sectors
            x = radius * math.cos(angle)
            z = radius * math.sin(angle)
            vertices.append([x, half_height, z])
            normals.append([0, 1, 0])
            colors.append([0.8, 0.8, 0.2])
            texcoords.append([(math.cos(angle) + 1) / 2, (math.sin(angle) + 1) / 2])
        
        for j in range(sectors):
            indices.extend([top_center_idx, top_center_idx + j + 1, top_center_idx + j + 2])
        
        # Bottom cap
        bot_center_idx = len(vertices)
        vertices.append([0, -half_height, 0])
        normals.append([0, -1, 0])
        colors.append([0.2, 0.8, 0.8])
        texcoords.append([0.5, 0.5])
        
        for j in range(sectors + 1):
            angle = j * 2 * math.pi / sectors
            x = radius * math.cos(angle)
            z = radius * math.sin(angle)
            vertices.append([x, -half_height, z])
            normals.append([0, -1, 0])
            colors.append([0.2, 0.8, 0.8])
            texcoords.append([(math.cos(angle) + 1) / 2, (math.sin(angle) + 1) / 2])
        
        for j in range(sectors):
            indices.extend([bot_center_idx, bot_center_idx + j + 2, bot_center_idx + j + 1])
        
        self.vertices = np.array(vertices, dtype=np.float32)
        self.normals = np.array(normals, dtype=np.float32)
        self.colors = np.array(colors, dtype=np.float32)
        self.texcoords = np.array(texcoords, dtype=np.float32)
        self.indices = np.array(indices, dtype=np.uint32)
        self.flat_color = np.array([0.8, 0.4, 0.2], dtype=np.float32)


class Cone3D(BaseShape):
    """3D Cone shape"""
    def __init__(self, vert_shader, frag_shader, sectors=32, height=1.0, radius=0.4):
        super().__init__(vert_shader, frag_shader)
        
        vertices = []
        normals = []
        colors = []
        indices = []
        
        half_height = height / 2
        slope = radius / height
        
        # Apex
        apex_idx = 0
        vertices.append([0, half_height, 0])
        normals.append([0, 1, 0])
        colors.append([1.0, 0.2, 0.2])
        
        # Base ring vertices for sides
        for j in range(sectors + 1):
            angle = j * 2 * math.pi / sectors
            x = radius * math.cos(angle)
            z = radius * math.sin(angle)
            vertices.append([x, -half_height, z])
            
            # Normal for cone side
            nx = math.cos(angle)
            nz = math.sin(angle)
            ny = slope
            length = math.sqrt(nx*nx + ny*ny + nz*nz)
            normals.append([nx/length, ny/length, nz/length])
            colors.append([(math.cos(angle) + 1) / 2, 0.5, (math.sin(angle) + 1) / 2])
        
        # Side triangles
        for j in range(sectors):
            indices.extend([apex_idx, j + 1, j + 2])
        
        # Bottom cap
        bot_center_idx = len(vertices)
        vertices.append([0, -half_height, 0])
        normals.append([0, -1, 0])
        colors.append([0.2, 0.2, 0.8])
        
        for j in range(sectors + 1):
            angle = j * 2 * math.pi / sectors
            x = radius * math.cos(angle)
            z = radius * math.sin(angle)
            vertices.append([x, -half_height, z])
            normals.append([0, -1, 0])
            colors.append([0.2, 0.4, 0.8])
        
        for j in range(sectors):
            indices.extend([bot_center_idx, bot_center_idx + j + 2, bot_center_idx + j + 1])
        
        self.vertices = np.array(vertices, dtype=np.float32)
        self.normals = np.array(normals, dtype=np.float32)
        self.colors = np.array(colors, dtype=np.float32)
        self.indices = np.array(indices, dtype=np.uint32)
        self.flat_color = np.array([0.9, 0.5, 0.1], dtype=np.float32)


class TruncatedCone3D(BaseShape):
    """3D Truncated Cone (Frustum) shape"""
    def __init__(self, vert_shader, frag_shader, sectors=32, height=1.0, bottom_radius=0.4, top_radius=0.2):
        super().__init__(vert_shader, frag_shader)
        
        vertices = []
        normals = []
        colors = []
        indices = []
        
        half_height = height / 2
        
        # Side vertices - bottom ring
        for j in range(sectors + 1):
            angle = j * 2 * math.pi / sectors
            x = bottom_radius * math.cos(angle)
            z = bottom_radius * math.sin(angle)
            vertices.append([x, -half_height, z])
            
            # Normal calculation for frustum
            dx = bottom_radius - top_radius
            ny = dx / height
            nx = math.cos(angle)
            nz = math.sin(angle)
            length = math.sqrt(nx*nx + ny*ny + nz*nz)
            normals.append([nx/length, ny/length, nz/length])
            colors.append([(math.cos(angle) + 1) / 2, 0.3, (math.sin(angle) + 1) / 2])
        
        # Side vertices - top ring
        for j in range(sectors + 1):
            angle = j * 2 * math.pi / sectors
            x = top_radius * math.cos(angle)
            z = top_radius * math.sin(angle)
            vertices.append([x, half_height, z])
            
            dx = bottom_radius - top_radius
            ny = dx / height
            nx = math.cos(angle)
            nz = math.sin(angle)
            length = math.sqrt(nx*nx + ny*ny + nz*nz)
            normals.append([nx/length, ny/length, nz/length])
            colors.append([(math.cos(angle) + 1) / 2, 0.7, (math.sin(angle) + 1) / 2])
        
        # Side indices
        for j in range(sectors):
            k1 = j
            k2 = j + sectors + 1
            indices.extend([k1, k2, k1 + 1])
            indices.extend([k1 + 1, k2, k2 + 1])
        
        # Top cap
        top_center_idx = len(vertices)
        vertices.append([0, half_height, 0])
        normals.append([0, 1, 0])
        colors.append([0.8, 0.8, 0.2])
        
        for j in range(sectors + 1):
            angle = j * 2 * math.pi / sectors
            x = top_radius * math.cos(angle)
            z = top_radius * math.sin(angle)
            vertices.append([x, half_height, z])
            normals.append([0, 1, 0])
            colors.append([0.8, 0.8, 0.2])
        
        for j in range(sectors):
            indices.extend([top_center_idx, top_center_idx + j + 1, top_center_idx + j + 2])
        
        # Bottom cap
        bot_center_idx = len(vertices)
        vertices.append([0, -half_height, 0])
        normals.append([0, -1, 0])
        colors.append([0.2, 0.8, 0.8])
        
        for j in range(sectors + 1):
            angle = j * 2 * math.pi / sectors
            x = bottom_radius * math.cos(angle)
            z = bottom_radius * math.sin(angle)
            vertices.append([x, -half_height, z])
            normals.append([0, -1, 0])
            colors.append([0.2, 0.8, 0.8])
        
        for j in range(sectors):
            indices.extend([bot_center_idx, bot_center_idx + j + 2, bot_center_idx + j + 1])
        
        self.vertices = np.array(vertices, dtype=np.float32)
        self.normals = np.array(normals, dtype=np.float32)
        self.colors = np.array(colors, dtype=np.float32)
        self.indices = np.array(indices, dtype=np.uint32)
        self.flat_color = np.array([0.6, 0.3, 0.7], dtype=np.float32)


class Tetrahedron3D(BaseShape):
    """3D Tetrahedron shape (4 faces)"""
    def __init__(self, vert_shader, frag_shader):
        super().__init__(vert_shader, frag_shader)
        
        # Regular tetrahedron vertices
        a = 0.5
        h = a * math.sqrt(2/3)
        
        v0 = [0, h * 2/3, 0]  # Top
        v1 = [-a/2, -h/3, a * math.sqrt(3)/3]  # Front left
        v2 = [a/2, -h/3, a * math.sqrt(3)/3]   # Front right  
        v3 = [0, -h/3, -a * math.sqrt(3) * 2/3]  # Back
        
        # Each face needs separate vertices for correct normals
        vertices = []
        normals = []
        colors = []
        
        faces = [
            (v0, v1, v2, [1.0, 0.0, 0.0]),  # Front face - Red
            (v0, v2, v3, [0.0, 1.0, 0.0]),  # Right face - Green
            (v0, v3, v1, [0.0, 0.0, 1.0]),  # Left face - Blue
            (v1, v3, v2, [1.0, 1.0, 0.0]),  # Bottom face - Yellow
        ]
        
        for face in faces:
            v_a, v_b, v_c, color = face
            # Calculate face normal
            edge1 = [v_b[i] - v_a[i] for i in range(3)]
            edge2 = [v_c[i] - v_a[i] for i in range(3)]
            normal = [
                edge1[1] * edge2[2] - edge1[2] * edge2[1],
                edge1[2] * edge2[0] - edge1[0] * edge2[2],
                edge1[0] * edge2[1] - edge1[1] * edge2[0]
            ]
            length = math.sqrt(sum(n*n for n in normal))
            normal = [n/length for n in normal]
            
            vertices.extend([v_a, v_b, v_c])
            normals.extend([normal, normal, normal])
            colors.extend([color, color, color])
        
        self.vertices = np.array(vertices, dtype=np.float32)
        self.normals = np.array(normals, dtype=np.float32)
        self.colors = np.array(colors, dtype=np.float32)
        self.indices = np.array(list(range(12)), dtype=np.uint32)
        self.flat_color = np.array([0.9, 0.7, 0.2], dtype=np.float32)


class Torus3D(BaseShape):
    """3D Torus shape"""
    def __init__(self, vert_shader, frag_shader, major_segments=24, minor_segments=12, 
                 major_radius=0.35, minor_radius=0.15):
        super().__init__(vert_shader, frag_shader)
        
        vertices = []
        normals = []
        colors = []
        indices = []
        
        for i in range(major_segments + 1):
            major_angle = i * 2 * math.pi / major_segments
            cos_major = math.cos(major_angle)
            sin_major = math.sin(major_angle)
            
            for j in range(minor_segments + 1):
                minor_angle = j * 2 * math.pi / minor_segments
                cos_minor = math.cos(minor_angle)
                sin_minor = math.sin(minor_angle)
                
                # Position
                x = (major_radius + minor_radius * cos_minor) * cos_major
                y = minor_radius * sin_minor
                z = (major_radius + minor_radius * cos_minor) * sin_major
                vertices.append([x, y, z])
                
                # Normal
                nx = cos_minor * cos_major
                ny = sin_minor
                nz = cos_minor * sin_major
                normals.append([nx, ny, nz])
                
                # Color
                colors.append([(cos_major + 1) / 2, (sin_minor + 1) / 2, (sin_major + 1) / 2])
        
        # Generate indices
        for i in range(major_segments):
            for j in range(minor_segments):
                k1 = i * (minor_segments + 1) + j
                k2 = k1 + minor_segments + 1
                
                indices.extend([k1, k2, k1 + 1])
                indices.extend([k1 + 1, k2, k2 + 1])
        
        self.vertices = np.array(vertices, dtype=np.float32)
        self.normals = np.array(normals, dtype=np.float32)
        self.colors = np.array(colors, dtype=np.float32)
        self.indices = np.array(indices, dtype=np.uint32)
        self.flat_color = np.array([0.7, 0.3, 0.5], dtype=np.float32)


class Prism3D(BaseShape):
    """3D Triangular Prism shape"""
    def __init__(self, vert_shader, frag_shader, height=0.8):
        super().__init__(vert_shader, frag_shader)
        
        # Triangular prism - equilateral triangle base
        r = 0.4  # Circumradius of triangle
        h = height / 2
        
        # Calculate triangle vertices
        angles = [math.pi/2, math.pi/2 + 2*math.pi/3, math.pi/2 + 4*math.pi/3]
        top_verts = [[r * math.cos(a), h, r * math.sin(a)] for a in angles]
        bot_verts = [[r * math.cos(a), -h, r * math.sin(a)] for a in angles]
        
        vertices = []
        normals = []
        colors = []
        indices = []
        
        # Top face
        for v in top_verts:
            vertices.append(v)
            normals.append([0, 1, 0])
            colors.append([0.2, 0.2, 0.8])
        indices.extend([0, 1, 2])
        
        # Bottom face
        base_idx = len(vertices)
        for v in bot_verts:
            vertices.append(v)
            normals.append([0, -1, 0])
            colors.append([0.8, 0.8, 0.2])
        indices.extend([base_idx, base_idx + 2, base_idx + 1])
        
        # Side faces
        face_colors = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
        for i in range(3):
            base_idx = len(vertices)
            i_next = (i + 1) % 3
            
            v0 = top_verts[i]
            v1 = top_verts[i_next]
            v2 = bot_verts[i_next]
            v3 = bot_verts[i]
            
            # Calculate normal
            edge1 = [v1[k] - v0[k] for k in range(3)]
            edge2 = [v3[k] - v0[k] for k in range(3)]
            normal = [
                edge1[1] * edge2[2] - edge1[2] * edge2[1],
                edge1[2] * edge2[0] - edge1[0] * edge2[2],
                edge1[0] * edge2[1] - edge1[1] * edge2[0]
            ]
            length = math.sqrt(sum(n*n for n in normal))
            normal = [n/length for n in normal]
            
            vertices.extend([v0, v1, v2, v3])
            normals.extend([normal] * 4)
            colors.extend([face_colors[i]] * 4)
            
            indices.extend([base_idx, base_idx + 1, base_idx + 2])
            indices.extend([base_idx, base_idx + 2, base_idx + 3])
        
        self.vertices = np.array(vertices, dtype=np.float32)
        self.normals = np.array(normals, dtype=np.float32)
        self.colors = np.array(colors, dtype=np.float32)
        self.indices = np.array(indices, dtype=np.uint32)
        self.flat_color = np.array([0.5, 0.7, 0.3], dtype=np.float32)


class MathSurface3D(BaseShape):
    """3D Mathematical Surface defined by z = f(x, y)"""
    def __init__(self, vert_shader, frag_shader, func_str="sin(sqrt(x*x + y*y)*3)*0.3", 
                 x_range=(-5, 5), y_range=(-5, 5), resolution=50):
        super().__init__(vert_shader, frag_shader)
        
        self.func_str = func_str
        self.resolution = resolution
        self.x_range = x_range
        self.y_range = y_range
        
        self._generate_surface()
    
    def _generate_surface(self):
        """Generate surface mesh from function"""
        vertices = []
        normals = []
        colors = []
        indices = []
        
        x_min, x_max = self.x_range
        y_min, y_max = self.y_range
        
        # Create safe evaluation environment
        safe_dict = {
            'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
            'sqrt': lambda x: math.sqrt(max(0, x)),  # Safe sqrt
            'exp': math.exp, 'log': lambda x: math.log(max(0.0001, x)),  # Safe log
            'abs': abs, 'pi': math.pi, 'e': math.e,
            'pow': pow, 'min': min, 'max': max
        }
        
        # First pass: calculate all z values to find min/max for normalization
        z_values = []
        xy_coords = []
        
        for i in range(self.resolution + 1):
            for j in range(self.resolution + 1):
                x = x_min + (x_max - x_min) * i / self.resolution
                y = y_min + (y_max - y_min) * j / self.resolution
                xy_coords.append((x, y))
                
                try:
                    safe_dict['x'] = x
                    safe_dict['y'] = y
                    z = eval(self.func_str, {"__builtins__": {}}, safe_dict)
                    if math.isnan(z) or math.isinf(z):
                        z = 0
                except:
                    z = 0
                
                z_values.append(z)
        
        # Calculate z range for normalization
        z_min = min(z_values)
        z_max = max(z_values)
        z_range = z_max - z_min if z_max != z_min else 1
        
        # Scale factor to fit in reasonable view (-0.5 to 0.5)
        scale_factor = 1.0 / z_range
        
        # Also scale x,y to fit in unit cube
        xy_scale = 1.0 / max(x_max - x_min, y_max - y_min)
        
        # Second pass: create vertices with normalized coordinates
        for idx, (x, y) in enumerate(xy_coords):
            z = z_values[idx]
            
            # Normalize z to [-0.5, 0.5] range
            z_normalized = (z - z_min) * scale_factor - 0.5
            
            # Scale x,y to fit
            x_scaled = (x - (x_min + x_max) / 2) * xy_scale
            y_scaled = (y - (y_min + y_max) / 2) * xy_scale
            
            vertices.append([x_scaled, z_normalized, y_scaled])
            
            # Approximate normal using central differences
            i = idx // (self.resolution + 1)
            j = idx % (self.resolution + 1)
            
            eps = (x_max - x_min) / self.resolution * 0.5
            try:
                safe_dict['x'] = x + eps
                safe_dict['y'] = y
                z_dx = eval(self.func_str, {"__builtins__": {}}, safe_dict)
                safe_dict['x'] = x - eps
                z_dx_neg = eval(self.func_str, {"__builtins__": {}}, safe_dict)
                dz_dx = (z_dx - z_dx_neg) / (2 * eps)
                
                safe_dict['x'] = x
                safe_dict['y'] = y + eps
                z_dy = eval(self.func_str, {"__builtins__": {}}, safe_dict)
                safe_dict['y'] = y - eps
                z_dy_neg = eval(self.func_str, {"__builtins__": {}}, safe_dict)
                dz_dy = (z_dy - z_dy_neg) / (2 * eps)
                
                # Scale derivatives
                dz_dx *= scale_factor / xy_scale
                dz_dy *= scale_factor / xy_scale
                
                normal = [-dz_dx, 1, -dz_dy]
                length = math.sqrt(sum(n*n for n in normal))
                if length > 0:
                    normal = [n/length for n in normal]
                else:
                    normal = [0, 1, 0]
            except:
                normal = [0, 1, 0]
            
            normals.append(normal)
            
            # Color based on normalized height (rainbow colormap)
            t = (z - z_min) / z_range  # 0 to 1
            # Rainbow: blue -> cyan -> green -> yellow -> red
            if t < 0.25:
                colors.append([0, t * 4, 1])
            elif t < 0.5:
                colors.append([0, 1, 1 - (t - 0.25) * 4])
            elif t < 0.75:
                colors.append([(t - 0.5) * 4, 1, 0])
            else:
                colors.append([1, 1 - (t - 0.75) * 4, 0])
        
        # Generate indices
        for i in range(self.resolution):
            for j in range(self.resolution):
                k = i * (self.resolution + 1) + j
                indices.extend([k, k + self.resolution + 1, k + 1])
                indices.extend([k + 1, k + self.resolution + 1, k + self.resolution + 2])
        
        self.vertices = np.array(vertices, dtype=np.float32)
        self.normals = np.array(normals, dtype=np.float32)
        self.colors = np.array(colors, dtype=np.float32)
        self.indices = np.array(indices, dtype=np.uint32)
        self.flat_color = np.array([0.3, 0.6, 0.9], dtype=np.float32)
    
    def update_function(self, func_str, x_range=None, y_range=None):
        """Update the mathematical function and regenerate surface"""
        self.func_str = func_str
        if x_range:
            self.x_range = x_range
        if y_range:
            self.y_range = y_range
        self._generate_surface()
        # Re-setup VAO
        self.vao = VAO()
        self.setup()


class OBJModel3D(BaseShape):
    """3D Model loaded from OBJ file"""
    def __init__(self, vert_shader, frag_shader, filepath=None):
        super().__init__(vert_shader, frag_shader)
        self.filepath = filepath
        
        if filepath:
            self._load_obj(filepath)
        else:
            # Default: simple triangle if no file
            self.vertices = np.array([[0, 0, 0], [1, 0, 0], [0.5, 1, 0]], dtype=np.float32)
            self.normals = np.array([[0, 0, 1], [0, 0, 1], [0, 0, 1]], dtype=np.float32)
            self.colors = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=np.float32)
            self.indices = np.array([0, 1, 2], dtype=np.uint32)
    
    def _load_obj(self, filepath):
        """Load OBJ file"""
        vertices = []
        normals = []
        tex_coords = []
        faces = []
        
        try:
            with open(filepath, 'r') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    
                    parts = line.split()
                    if not parts:
                        continue
                    
                    if parts[0] == 'v':
                        vertices.append([float(parts[1]), float(parts[2]), float(parts[3])])
                    elif parts[0] == 'vn':
                        normals.append([float(parts[1]), float(parts[2]), float(parts[3])])
                    elif parts[0] == 'vt':
                        tex_coords.append([float(parts[1]), float(parts[2])])
                    elif parts[0] == 'f':
                        face = []
                        for p in parts[1:]:
                            indices = p.split('/')
                            v_idx = int(indices[0]) - 1
                            vt_idx = int(indices[1]) - 1 if len(indices) > 1 and indices[1] else -1
                            vn_idx = int(indices[2]) - 1 if len(indices) > 2 and indices[2] else -1
                            face.append((v_idx, vt_idx, vn_idx))
                        faces.append(face)
        except Exception as e:
            print(f"Error loading OBJ file: {e}")
            self.vertices = np.array([[0, 0, 0]], dtype=np.float32)
            self.normals = np.array([[0, 1, 0]], dtype=np.float32)
            self.colors = np.array([[1, 1, 1]], dtype=np.float32)
            self.indices = np.array([0], dtype=np.uint32)
            return
        
        # Process faces - expand to individual triangles
        final_vertices = []
        final_normals = []
        final_colors = []
        final_indices = []
        
        # Normalize vertices to fit in unit cube
        if vertices:
            v_array = np.array(vertices)
            center = (v_array.max(axis=0) + v_array.min(axis=0)) / 2
            scale = max(v_array.max(axis=0) - v_array.min(axis=0))
            vertices = [[(v[i] - center[i]) / scale for i in range(3)] for v in vertices]
        
        for face in faces:
            # Triangulate face if it has more than 3 vertices
            for i in range(1, len(face) - 1):
                for idx in [0, i, i + 1]:
                    v_idx, vt_idx, vn_idx = face[idx]
                    
                    final_vertices.append(vertices[v_idx])
                    
                    if vn_idx >= 0 and vn_idx < len(normals):
                        final_normals.append(normals[vn_idx])
                    else:
                        # Calculate face normal
                        v0 = vertices[face[0][0]]
                        v1 = vertices[face[1][0]]
                        v2 = vertices[face[2][0]]
                        edge1 = [v1[j] - v0[j] for j in range(3)]
                        edge2 = [v2[j] - v0[j] for j in range(3)]
                        normal = [
                            edge1[1] * edge2[2] - edge1[2] * edge2[1],
                            edge1[2] * edge2[0] - edge1[0] * edge2[2],
                            edge1[0] * edge2[1] - edge1[1] * edge2[0]
                        ]
                        length = math.sqrt(sum(n*n for n in normal)) or 1
                        final_normals.append([n/length for n in normal])
                    
                    # Generate color based on position
                    v = vertices[v_idx]
                    final_colors.append([(v[0] + 0.5), (v[1] + 0.5), (v[2] + 0.5)])
                    
                    final_indices.append(len(final_indices))
        
        if final_vertices:
            self.vertices = np.array(final_vertices, dtype=np.float32)
            self.normals = np.array(final_normals, dtype=np.float32)
            self.colors = np.array(final_colors, dtype=np.float32)
            self.indices = np.array(final_indices, dtype=np.uint32)
        else:
            self.vertices = np.array([[0, 0, 0]], dtype=np.float32)
            self.normals = np.array([[0, 1, 0]], dtype=np.float32)
            self.colors = np.array([[1, 1, 1]], dtype=np.float32)
            self.indices = np.array([0], dtype=np.uint32)
        
        self.flat_color = np.array([0.7, 0.7, 0.7], dtype=np.float32)

        