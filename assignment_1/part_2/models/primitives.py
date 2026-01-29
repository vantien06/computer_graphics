"""
Primitive shapes for atom and molecule visualization
Sphere (for atoms, electrons, nucleus) and Cylinder (for bonds)
TextLabel for displaying atom names
"""

import numpy as np
import OpenGL.GL as GL
import math
import os
import sys

# Add path for libs
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from libs.shader import Shader
from libs.buffer import VAO, UManager

# Try to import PIL for text rendering
try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


class Sphere:
    """Sphere primitive for representing atoms and electrons"""
    
    def __init__(self, vert_shader, frag_shader, radius=1.0, slices=32, stacks=16, color=(1.0, 0.0, 0.0)):
        self.vao = VAO()
        self.shader = Shader(vert_shader, frag_shader)
        self.uma = UManager(self.shader)
        self.radius = radius
        self.slices = slices
        self.stacks = stacks
        self.color = np.array(color, dtype=np.float32)
        self._generate_geometry()
    
    def _generate_geometry(self):
        """Generate sphere vertices, normals, colors, and indices"""
        vertices = []
        normals = []
        colors = []
        indices = []
        
        for i in range(self.stacks + 1):
            lat = math.pi * (-0.5 + float(i) / self.stacks)
            y = math.sin(lat)
            cos_lat = math.cos(lat)
            
            for j in range(self.slices + 1):
                lon = 2 * math.pi * float(j) / self.slices
                x = math.cos(lon) * cos_lat
                z = math.sin(lon) * cos_lat
                
                vertices.append([x * self.radius, y * self.radius, z * self.radius])
                normals.append([x, y, z])
                colors.append(self.color.tolist())
        
        # Generate indices
        for i in range(self.stacks):
            for j in range(self.slices):
                first = i * (self.slices + 1) + j
                second = first + self.slices + 1
                
                indices.extend([first, second, first + 1])
                indices.extend([second, second + 1, first + 1])
        
        self.vertices = np.array(vertices, dtype=np.float32)
        self.normals = np.array(normals, dtype=np.float32)
        self.colors = np.array(colors, dtype=np.float32)
        self.indices = np.array(indices, dtype=np.uint32)
    
    def setup(self):
        """Setup VAO and VBOs"""
        self.vao.add_vbo(0, self.vertices, ncomponents=3, stride=0, offset=None)
        self.vao.add_vbo(1, self.colors, ncomponents=3, stride=0, offset=None)
        self.vao.add_vbo(2, self.normals, ncomponents=3, stride=0, offset=None)
        self.vao.add_ebo(self.indices)
        
        # Setup lighting uniforms
        self.uma.upload_uniform_scalar1f(100.0, 'shininess')
        self.uma.upload_uniform_vector3fv(np.array([5, 5, 10], dtype=np.float32), 'light_pos')
        
        return self
    
    def draw(self, projection, view, model, render_mode=1, flat_color=None):
        """Draw the sphere"""
        GL.glUseProgram(self.shader.render_idx)
        
        self.uma.upload_uniform_matrix4fv(projection, 'projection', True)
        self.uma.upload_uniform_matrix4fv(view, 'view', True)
        self.uma.upload_uniform_matrix4fv(model, 'model', True)
        self.uma.upload_uniform_scalar1i(render_mode, 'render_mode')
        
        if flat_color is not None:
            self.uma.upload_uniform_vector3fv(np.array(flat_color, dtype=np.float32), 'flat_color')
        else:
            self.uma.upload_uniform_vector3fv(self.color, 'flat_color')
        
        self.vao.activate()
        GL.glDrawElements(GL.GL_TRIANGLES, len(self.indices), GL.GL_UNSIGNED_INT, None)
        self.vao.deactivate()


class Cylinder:
    """Cylinder primitive for representing bonds between atoms"""
    
    def __init__(self, vert_shader, frag_shader, radius=0.1, height=1.0, slices=16, color=(0.6, 0.6, 0.6)):
        self.vao = VAO()
        self.shader = Shader(vert_shader, frag_shader)
        self.uma = UManager(self.shader)
        self.radius = radius
        self.height = height
        self.slices = slices
        self.color = np.array(color, dtype=np.float32)
        self._generate_geometry()
    
    def _generate_geometry(self):
        """Generate cylinder vertices, normals, colors, and indices"""
        vertices = []
        normals = []
        colors = []
        indices = []
        
        # Generate side vertices
        for i in range(self.slices + 1):
            angle = 2 * math.pi * i / self.slices
            x = math.cos(angle) * self.radius
            z = math.sin(angle) * self.radius
            
            # Bottom vertex
            vertices.append([x, -self.height / 2, z])
            normals.append([math.cos(angle), 0, math.sin(angle)])
            colors.append(self.color.tolist())
            
            # Top vertex
            vertices.append([x, self.height / 2, z])
            normals.append([math.cos(angle), 0, math.sin(angle)])
            colors.append(self.color.tolist())
        
        # Side indices
        for i in range(self.slices):
            base = i * 2
            indices.extend([base, base + 1, base + 2])
            indices.extend([base + 1, base + 3, base + 2])
        
        # Bottom cap center
        bottom_center_idx = len(vertices)
        vertices.append([0, -self.height / 2, 0])
        normals.append([0, -1, 0])
        colors.append(self.color.tolist())
        
        # Top cap center
        top_center_idx = len(vertices)
        vertices.append([0, self.height / 2, 0])
        normals.append([0, 1, 0])
        colors.append(self.color.tolist())
        
        # Cap vertices
        cap_start = len(vertices)
        for i in range(self.slices + 1):
            angle = 2 * math.pi * i / self.slices
            x = math.cos(angle) * self.radius
            z = math.sin(angle) * self.radius
            
            # Bottom cap vertex
            vertices.append([x, -self.height / 2, z])
            normals.append([0, -1, 0])
            colors.append(self.color.tolist())
            
            # Top cap vertex
            vertices.append([x, self.height / 2, z])
            normals.append([0, 1, 0])
            colors.append(self.color.tolist())
        
        # Cap indices
        for i in range(self.slices):
            base = cap_start + i * 2
            # Bottom cap
            indices.extend([bottom_center_idx, base + 2, base])
            # Top cap
            indices.extend([top_center_idx, base + 1, base + 3])
        
        self.vertices = np.array(vertices, dtype=np.float32)
        self.normals = np.array(normals, dtype=np.float32)
        self.colors = np.array(colors, dtype=np.float32)
        self.indices = np.array(indices, dtype=np.uint32)
    
    def setup(self):
        """Setup VAO and VBOs"""
        self.vao.add_vbo(0, self.vertices, ncomponents=3, stride=0, offset=None)
        self.vao.add_vbo(1, self.colors, ncomponents=3, stride=0, offset=None)
        self.vao.add_vbo(2, self.normals, ncomponents=3, stride=0, offset=None)
        self.vao.add_ebo(self.indices)
        
        # Setup lighting uniforms
        self.uma.upload_uniform_scalar1f(100.0, 'shininess')
        self.uma.upload_uniform_vector3fv(np.array([5, 5, 10], dtype=np.float32), 'light_pos')
        
        return self
    
    def draw(self, projection, view, model, render_mode=1, flat_color=None):
        """Draw the cylinder"""
        GL.glUseProgram(self.shader.render_idx)
        
        self.uma.upload_uniform_matrix4fv(projection, 'projection', True)
        self.uma.upload_uniform_matrix4fv(view, 'view', True)
        self.uma.upload_uniform_matrix4fv(model, 'model', True)
        self.uma.upload_uniform_scalar1i(render_mode, 'render_mode')
        
        if flat_color is not None:
            self.uma.upload_uniform_vector3fv(np.array(flat_color, dtype=np.float32), 'flat_color')
        else:
            self.uma.upload_uniform_vector3fv(self.color, 'flat_color')
        
        self.vao.activate()
        GL.glDrawElements(GL.GL_TRIANGLES, len(self.indices), GL.GL_UNSIGNED_INT, None)
        self.vao.deactivate()


class OrbitRing:
    """Ring/Circle primitive for representing electron orbits"""
    
    def __init__(self, vert_shader, frag_shader, radius=1.0, segments=64, 
                 color=(0.4, 0.6, 0.9)):
        self.vao = VAO()
        self.shader = Shader(vert_shader, frag_shader)
        self.uma = UManager(self.shader)
        self.radius = radius
        self.segments = segments
        self.color = np.array(color, dtype=np.float32)
        self._generate_geometry()
    
    def _generate_geometry(self):
        vertices = []
        normals = []
        colors = []
        indices = []
        
        tube_radius = 0.012
        tube_segments = 6
        
        for i in range(self.segments):
            angle = 2 * math.pi * i / self.segments
            cx = self.radius * math.cos(angle)
            cz = self.radius * math.sin(angle)
            
            for j in range(tube_segments):
                tube_angle = 2 * math.pi * j / tube_segments
                nx = math.cos(angle) * math.cos(tube_angle)
                ny = math.sin(tube_angle)
                nz = math.sin(angle) * math.cos(tube_angle)
                vx = cx + tube_radius * nx
                vy = tube_radius * ny
                vz = cz + tube_radius * nz
                vertices.append([vx, vy, vz])
                normals.append([nx, ny, nz])
                colors.append(self.color.tolist())
        
        for i in range(self.segments):
            next_i = (i + 1) % self.segments
            for j in range(tube_segments):
                next_j = (j + 1) % tube_segments
                v0 = i * tube_segments + j
                v1 = i * tube_segments + next_j
                v2 = next_i * tube_segments + j
                v3 = next_i * tube_segments + next_j
                indices.extend([v0, v2, v1])
                indices.extend([v1, v2, v3])
        
        self.vertices = np.array(vertices, dtype=np.float32)
        self.normals = np.array(normals, dtype=np.float32)
        self.colors = np.array(colors, dtype=np.float32)
        self.indices = np.array(indices, dtype=np.uint32)
    
    def setup(self):
        self.vao.add_vbo(0, self.vertices, ncomponents=3, stride=0, offset=None)
        self.vao.add_vbo(1, self.colors, ncomponents=3, stride=0, offset=None)
        self.vao.add_vbo(2, self.normals, ncomponents=3, stride=0, offset=None)
        self.vao.add_ebo(self.indices)
        self.uma.upload_uniform_scalar1f(50.0, 'shininess')
        self.uma.upload_uniform_vector3fv(np.array([5, 5, 10], dtype=np.float32), 'light_pos')
        return self
    
    def draw(self, projection, view, model, render_mode=1, flat_color=None):
        GL.glUseProgram(self.shader.render_idx)
        self.uma.upload_uniform_matrix4fv(projection, 'projection', True)
        self.uma.upload_uniform_matrix4fv(view, 'view', True)
        self.uma.upload_uniform_matrix4fv(model, 'model', True)
        self.uma.upload_uniform_scalar1i(render_mode, 'render_mode')
        if flat_color is not None:
            self.uma.upload_uniform_vector3fv(np.array(flat_color, dtype=np.float32), 'flat_color')
        else:
            self.uma.upload_uniform_vector3fv(self.color, 'flat_color')
        self.vao.activate()
        GL.glDrawElements(GL.GL_TRIANGLES, len(self.indices), GL.GL_UNSIGNED_INT, None)
        self.vao.deactivate()


class TextLabel:
    """
    Billboard text label for displaying atom/element names.
    Creates a textured quad that always faces the camera.
    """
    
    # Class-level texture cache to avoid recreating textures
    _texture_cache = {}
    
    def __init__(self, vert_shader, frag_shader, text="", color=(1.0, 1.0, 1.0), 
                 scale=0.15, font_size=48):
        self.text = text
        self.color = np.array(color, dtype=np.float32)
        self.scale = scale
        self.font_size = font_size
        self.texture_id = None
        self.vao = None
        self.shader = None
        self.uma = None
        self.vert_shader = vert_shader
        self.frag_shader = frag_shader
        self.aspect_ratio = 1.0
        
    def setup(self):
        """Setup the text label"""
        if not PIL_AVAILABLE:
            print("Warning: PIL not available, text labels disabled")
            return self
            
        # Get shader directory and use text shaders
        shader_dir = os.path.dirname(self.vert_shader)
        text_vert = os.path.join(shader_dir, "text.vert")
        text_frag = os.path.join(shader_dir, "text.frag")
        
        self.shader = Shader(text_vert, text_frag)
        self.uma = UManager(self.shader)
        
        # Create texture from text
        self._create_text_texture()
        
        # Create quad geometry
        self._create_quad()
        
        return self
    
    def _create_text_texture(self):
        """Create a texture with rendered text"""
        if self.text in TextLabel._texture_cache:
            self.texture_id, self.aspect_ratio = TextLabel._texture_cache[self.text]
            return
            
        # Create image with text
        padding = 10
        
        # Try to use a default font
        try:
            font = ImageFont.truetype("arial.ttf", self.font_size)
        except:
            try:
                font = ImageFont.truetype("DejaVuSans.ttf", self.font_size)
            except:
                font = ImageFont.load_default()
        
        # Get text bounding box
        dummy_img = Image.new('RGBA', (1, 1))
        dummy_draw = ImageDraw.Draw(dummy_img)
        bbox = dummy_draw.textbbox((0, 0), self.text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Create properly sized image
        img_width = text_width + 2 * padding
        img_height = text_height + 2 * padding
        
        # Make power of 2 for better compatibility
        img_width = max(64, int(2 ** np.ceil(np.log2(img_width))))
        img_height = max(64, int(2 ** np.ceil(np.log2(img_height))))
        
        self.aspect_ratio = img_width / img_height
        
        # Create image with transparent background
        image = Image.new('RGBA', (img_width, img_height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        # Center text
        x = (img_width - text_width) // 2
        y = (img_height - text_height) // 2
        
        # Draw text in white (we'll colorize in shader)
        draw.text((x, y), self.text, font=font, fill=(255, 255, 255, 255))
        
        # Flip image vertically for OpenGL
        image = image.transpose(Image.FLIP_TOP_BOTTOM)
        
        # Convert to bytes
        img_data = np.array(image, dtype=np.uint8)
        
        # Create OpenGL texture
        self.texture_id = GL.glGenTextures(1)
        GL.glBindTexture(GL.GL_TEXTURE_2D, self.texture_id)
        GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_WRAP_S, GL.GL_CLAMP_TO_EDGE)
        GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_WRAP_T, GL.GL_CLAMP_TO_EDGE)
        GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_MIN_FILTER, GL.GL_LINEAR)
        GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_MAG_FILTER, GL.GL_LINEAR)
        GL.glTexImage2D(GL.GL_TEXTURE_2D, 0, GL.GL_RGBA, img_width, img_height, 0,
                       GL.GL_RGBA, GL.GL_UNSIGNED_BYTE, img_data)
        GL.glBindTexture(GL.GL_TEXTURE_2D, 0)
        
        # Cache the texture
        TextLabel._texture_cache[self.text] = (self.texture_id, self.aspect_ratio)
    
    def _create_quad(self):
        """Create a quad for the text billboard"""
        # Quad vertices (centered at origin, facing +Z)
        half_width = self.scale * self.aspect_ratio * 0.5
        half_height = self.scale * 0.5
        
        vertices = np.array([
            [-half_width, -half_height, 0.0],
            [ half_width, -half_height, 0.0],
            [ half_width,  half_height, 0.0],
            [-half_width,  half_height, 0.0],
        ], dtype=np.float32)
        
        texcoords = np.array([
            [0.0, 0.0],
            [1.0, 0.0],
            [1.0, 1.0],
            [0.0, 1.0],
        ], dtype=np.float32)
        
        indices = np.array([0, 1, 2, 0, 2, 3], dtype=np.uint32)
        
        # Create VAO
        self.vao = VAO()
        self.vao.add_vbo(0, vertices, ncomponents=3, stride=0, offset=None)
        self.vao.add_vbo(1, texcoords, ncomponents=2, stride=0, offset=None)
        self.vao.add_ebo(indices)
        self.indices_count = len(indices)
    
    def set_text(self, text):
        """Change the text"""
        if text != self.text:
            self.text = text
            if PIL_AVAILABLE and self.shader is not None:
                self._create_text_texture()
                self._create_quad()
    
    def draw(self, projection, view, model, position=(0, 0, 0)):
        """
        Draw the text label at the given position.
        Creates a billboard effect by extracting rotation from view matrix.
        """
        if not PIL_AVAILABLE or self.shader is None or self.texture_id is None:
            return
            
        GL.glUseProgram(self.shader.render_idx)
        
        # Enable blending for transparency
        GL.glEnable(GL.GL_BLEND)
        GL.glBlendFunc(GL.GL_SRC_ALPHA, GL.GL_ONE_MINUS_SRC_ALPHA)
        GL.glDisable(GL.GL_DEPTH_TEST)
        
        # Create billboard model matrix
        # Extract the rotation part from view matrix and invert it
        view_rotation = np.array(view[:3, :3], dtype=np.float32)
        billboard_rotation = np.eye(4, dtype=np.float32)
        billboard_rotation[:3, :3] = view_rotation.T  # Transpose = inverse for rotation
        
        # Apply position
        pos = np.array(position, dtype=np.float32)
        billboard_model = model.copy()
        billboard_model[0, 3] += pos[0]
        billboard_model[1, 3] += pos[1]
        billboard_model[2, 3] += pos[2]
        
        # Combine: translate then rotate to face camera
        final_model = billboard_model @ billboard_rotation
        
        # Upload uniforms
        self.uma.upload_uniform_matrix4fv(projection, 'projection', True)
        self.uma.upload_uniform_matrix4fv(view, 'view', True)
        self.uma.upload_uniform_matrix4fv(final_model, 'model', True)
        self.uma.upload_uniform_vector3fv(self.color, 'textColor')
        
        # Bind texture
        GL.glActiveTexture(GL.GL_TEXTURE0)
        GL.glBindTexture(GL.GL_TEXTURE_2D, self.texture_id)
        
        # Get uniform location and set it
        tex_loc = GL.glGetUniformLocation(self.shader.render_idx, 'textTexture')
        GL.glUniform1i(tex_loc, 0)
        
        # Draw quad
        self.vao.activate()
        GL.glDrawElements(GL.GL_TRIANGLES, self.indices_count, GL.GL_UNSIGNED_INT, None)
        self.vao.deactivate()
        
        # Restore state
        GL.glBindTexture(GL.GL_TEXTURE_2D, 0)
        GL.glEnable(GL.GL_DEPTH_TEST)
        GL.glDisable(GL.GL_BLEND)


class ScreenTextLabel:
    """
    Fixed screen-space text label for displaying names at a specific screen position.
    Renders at a fixed position (e.g., bottom-left corner) regardless of camera view.
    """
    
    # Class-level texture cache to avoid recreating textures
    _texture_cache = {}
    
    def __init__(self, vert_shader, frag_shader, text="", color=(1.0, 1.0, 1.0), 
                 font_size=36):
        self.text = text
        self.color = np.array(color, dtype=np.float32)
        self.font_size = font_size
        self.texture_id = None
        self.vao = None
        self.shader = None
        self.uma = None
        self.vert_shader = vert_shader
        self.frag_shader = frag_shader
        self.img_width = 0
        self.img_height = 0
        
    def setup(self):
        """Setup the screen text label"""
        if not PIL_AVAILABLE:
            print("Warning: PIL not available, text labels disabled")
            return self
            
        # Get shader directory and use text shaders
        shader_dir = os.path.dirname(self.vert_shader)
        text_vert = os.path.join(shader_dir, "text.vert")
        text_frag = os.path.join(shader_dir, "text.frag")
        
        self.shader = Shader(text_vert, text_frag)
        self.uma = UManager(self.shader)
        
        # Create texture from text
        self._create_text_texture()
        
        return self
    
    def _create_text_texture(self):
        """Create a texture with rendered text"""
        cache_key = (self.text, self.font_size)
        if cache_key in ScreenTextLabel._texture_cache:
            self.texture_id, self.img_width, self.img_height = ScreenTextLabel._texture_cache[cache_key]
            return
            
        # Create image with text
        padding = 10
        
        # Try to use a default font
        try:
            font = ImageFont.truetype("arial.ttf", self.font_size)
        except:
            try:
                font = ImageFont.truetype("DejaVuSans.ttf", self.font_size)
            except:
                font = ImageFont.load_default()
        
        # Get text bounding box
        dummy_img = Image.new('RGBA', (1, 1))
        dummy_draw = ImageDraw.Draw(dummy_img)
        bbox = dummy_draw.textbbox((0, 0), self.text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Create properly sized image
        self.img_width = text_width + 2 * padding
        self.img_height = text_height + 2 * padding
        
        # Create image with transparent background
        image = Image.new('RGBA', (self.img_width, self.img_height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        # Center text
        x = padding
        y = padding
        
        # Draw text in white (we'll colorize in shader)
        draw.text((x, y), self.text, font=font, fill=(255, 255, 255, 255))
        
        # Flip image vertically for OpenGL
        image = image.transpose(Image.FLIP_TOP_BOTTOM)
        
        # Convert to bytes
        img_data = np.array(image, dtype=np.uint8)
        
        # Create OpenGL texture
        self.texture_id = GL.glGenTextures(1)
        GL.glBindTexture(GL.GL_TEXTURE_2D, self.texture_id)
        GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_WRAP_S, GL.GL_CLAMP_TO_EDGE)
        GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_WRAP_T, GL.GL_CLAMP_TO_EDGE)
        GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_MIN_FILTER, GL.GL_LINEAR)
        GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_MAG_FILTER, GL.GL_LINEAR)
        GL.glTexImage2D(GL.GL_TEXTURE_2D, 0, GL.GL_RGBA, self.img_width, self.img_height, 0,
                       GL.GL_RGBA, GL.GL_UNSIGNED_BYTE, img_data)
        GL.glBindTexture(GL.GL_TEXTURE_2D, 0)
        
        # Cache the texture
        ScreenTextLabel._texture_cache[cache_key] = (self.texture_id, self.img_width, self.img_height)
    
    def set_text(self, text):
        """Change the text"""
        if text != self.text:
            self.text = text
            if PIL_AVAILABLE and self.shader is not None:
                self._create_text_texture()
    
    def draw(self, window_width, window_height, x_offset=20, y_offset=20):
        """
        Draw the text label at a fixed screen position (bottom-left by default).
        x_offset, y_offset: offset from bottom-left corner in pixels.
        """
        if not PIL_AVAILABLE or self.shader is None or self.texture_id is None:
            return
            
        GL.glUseProgram(self.shader.render_idx)
        
        # Enable blending for transparency
        GL.glEnable(GL.GL_BLEND)
        GL.glBlendFunc(GL.GL_SRC_ALPHA, GL.GL_ONE_MINUS_SRC_ALPHA)
        GL.glDisable(GL.GL_DEPTH_TEST)
        
        # Create orthographic projection for screen-space rendering
        # Maps pixel coordinates to [-1, 1] NDC
        ortho_projection = np.array([
            [2.0 / window_width, 0, 0, -1],
            [0, 2.0 / window_height, 0, -1],
            [0, 0, -1, 0],
            [0, 0, 0, 1]
        ], dtype=np.float32)
        
        # Identity view matrix (no camera transformation)
        view = np.eye(4, dtype=np.float32)
        
        # Position the quad at bottom-left + offset
        # Quad vertices are in pixels
        x = x_offset
        y = y_offset
        w = self.img_width
        h = self.img_height
        
        vertices = np.array([
            [x, y, 0.0],
            [x + w, y, 0.0],
            [x + w, y + h, 0.0],
            [x, y + h, 0.0],
        ], dtype=np.float32)
        
        texcoords = np.array([
            [0.0, 0.0],
            [1.0, 0.0],
            [1.0, 1.0],
            [0.0, 1.0],
        ], dtype=np.float32)
        
        indices = np.array([0, 1, 2, 0, 2, 3], dtype=np.uint32)
        
        # Create temporary VAO for this draw call
        temp_vao = VAO()
        temp_vao.add_vbo(0, vertices, ncomponents=3, stride=0, offset=None)
        temp_vao.add_vbo(1, texcoords, ncomponents=2, stride=0, offset=None)
        temp_vao.add_ebo(indices)
        
        # Model matrix is identity (position is in vertices)
        model = np.eye(4, dtype=np.float32)
        
        # Upload uniforms
        self.uma.upload_uniform_matrix4fv(ortho_projection, 'projection', True)
        self.uma.upload_uniform_matrix4fv(view, 'view', True)
        self.uma.upload_uniform_matrix4fv(model, 'model', True)
        self.uma.upload_uniform_vector3fv(self.color, 'textColor')
        
        # Bind texture
        GL.glActiveTexture(GL.GL_TEXTURE0)
        GL.glBindTexture(GL.GL_TEXTURE_2D, self.texture_id)
        
        # Get uniform location and set it
        tex_loc = GL.glGetUniformLocation(self.shader.render_idx, 'textTexture')
        GL.glUniform1i(tex_loc, 0)
        
        # Draw quad
        temp_vao.activate()
        GL.glDrawElements(GL.GL_TRIANGLES, 6, GL.GL_UNSIGNED_INT, None)
        temp_vao.deactivate()
        
        # Restore state
        GL.glBindTexture(GL.GL_TEXTURE_2D, 0)
        GL.glEnable(GL.GL_DEPTH_TEST)
        GL.glDisable(GL.GL_BLEND)