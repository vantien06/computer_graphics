# ============================================================================
# VIEWER GUI - Giao diện đồ họa để hiển thị và điều khiển các hình học
# ============================================================================

import os, sys
# Xóa màn hình console (cls cho Windows, clear cho Linux/Mac)
os.system('cls' if os.name == 'nt' else 'clear')

# Import các thư viện cần thiết
import OpenGL.GL as GL      # Thư viện OpenGL để vẽ đồ họa 3D
import glfw                  # Thư viện tạo cửa sổ và xử lý sự kiện
import numpy as np           # Thư viện tính toán số học
import tkinter as tk         # Thư viện tạo giao diện GUI
from tkinter import ttk, colorchooser, filedialog, simpledialog

# Thêm đường dẫn thư viện libs vào sys.path để có thể import
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import Trackball để điều khiển camera (xoay, zoom, pan)
from libs.transform import Trackball
# Import tất cả các lớp hình học 2D và 3D từ module shapes
from shapes import (Triangle2D, Rectangle2D, Pentagon2D, Hexagon2D, 
                    Circle2D, Ellipse2D, Trapezoid2D, Star2D, Arrow2D, 
                    Cube3D, Sphere3D, Cylinder3D, Cone3D, TruncatedCone3D,
                    Tetrahedron3D, Torus3D, Prism3D, MathSurface3D, OBJModel3D)

# ============================================================================
# HẰNG SỐ CHẾ ĐỘ RENDER (Các kiểu tô màu/chiếu sáng)
# ============================================================================
# Flat: Tô màu đơn sắc, không có hiệu ứng ánh sáng
RENDER_FLAT = 0
# Gouraud: Tính toán ánh sáng tại các đỉnh, nội suy màu trên bề mặt
RENDER_GOURAUD = 1
# Phong: Tính toán ánh sáng tại từng pixel, cho kết quả mịn nhất
RENDER_PHONG = 2
# Wireframe: Chỉ vẽ khung dây (các cạnh)
RENDER_WIREFRAME = 3
# Texture: Ánh xạ texture từ file ảnh
RENDER_TEXTURE = 4

# ============================================================================
# HẰNG SỐ CÁC LOẠI HÌNH - 2D (Hình phẳng)
# ============================================================================
SHAPE_TRIANGLE = 0      # Tam giác
SHAPE_RECTANGLE = 1     # Hình chữ nhật
SHAPE_PENTAGON = 2      # Ngũ giác
SHAPE_HEXAGON = 3       # Lục giác
SHAPE_CIRCLE = 4        # Hình tròn
SHAPE_ELLIPSE = 5       # Hình elip
SHAPE_TRAPEZOID = 6     # Hình thang
SHAPE_STAR = 7          # Hình ngôi sao
SHAPE_ARROW = 8         # Hình mũi tên

# ============================================================================
# HẰNG SỐ CÁC LOẠI HÌNH - 3D (Khối)
# ============================================================================
SHAPE_CUBE = 9              # Hình hộp (lập phương)
SHAPE_SPHERE = 10           # Hình cầu
SHAPE_CYLINDER = 11         # Hình trụ
SHAPE_CONE = 12             # Hình nón
SHAPE_TRUNCATED_CONE = 13   # Hình nón cụt
SHAPE_TETRAHEDRON = 14      # Tứ diện
SHAPE_TORUS = 15            # Hình xuyến (bánh donut)
SHAPE_PRISM = 16            # Lăng trụ
SHAPE_MATH_SURFACE = 17     # Bề mặt toán học (z = f(x,y))
SHAPE_OBJ_MODEL = 18        # Model từ file OBJ

# Từ điển ánh xạ mã hình sang tên hiển thị
SHAPE_NAMES = {
    SHAPE_TRIANGLE: "Triangle (2D)",
    SHAPE_RECTANGLE: "Rectangle (2D)",
    SHAPE_PENTAGON: "Pentagon (2D)",
    SHAPE_HEXAGON: "Hexagon (2D)",
    SHAPE_CIRCLE: "Circle (2D)",
    SHAPE_ELLIPSE: "Ellipse (2D)",
    SHAPE_TRAPEZOID: "Trapezoid (2D)",
    SHAPE_STAR: "Star (2D)",
    SHAPE_ARROW: "Arrow (2D)",
    SHAPE_CUBE: "Cube (3D)",
    SHAPE_SPHERE: "Sphere (3D)",
    SHAPE_CYLINDER: "Cylinder (3D)",
    SHAPE_CONE: "Cone (3D)",
    SHAPE_TRUNCATED_CONE: "Truncated Cone (3D)",
    SHAPE_TETRAHEDRON: "Tetrahedron (3D)",
    SHAPE_TORUS: "Torus (3D)",
    SHAPE_PRISM: "Prism (3D)",
    SHAPE_MATH_SURFACE: "Math Surface (3D)",
    SHAPE_OBJ_MODEL: "OBJ Model",
}


# ============================================================================
# LỚP VIEWER - Cửa sổ hiển thị đồ họa chính với bảng điều khiển Tkinter
# ============================================================================
class Viewer:
    """
    Lớp Viewer: Quản lý cửa sổ GLFW để vẽ đồ họa và bảng điều khiển Tkinter
    - Cửa sổ GLFW: Hiển thị hình học 3D với OpenGL
    - Bảng điều khiển Tkinter: Cho phép người dùng chọn hình, chế độ render, màu sắc
    """
    
    def __init__(self, width=800, height=800):
        """
        Khởi tạo Viewer với kích thước cửa sổ mặc định 800x800 pixel
        """
        self.width = width
        self.height = height
        self.running = True     # Cờ để kiểm soát vòng lặp chính
        
        # Tạo bảng điều khiển Tkinter trước (phải tạo trước GLFW)
        self._create_control_panel()
        
        # ====================================================================
        # KHỞI TẠO GLFW VÀ OPENGL
        # ====================================================================
        if not glfw.init():
            raise RuntimeError("Không thể khởi tạo GLFW")
        
        # Cấu hình OpenGL context - yêu cầu phiên bản 3.3 Core Profile
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)     # Phiên bản chính: 3
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)     # Phiên bản phụ: 3
        glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, GL.GL_TRUE)    # Tương thích tiến
        glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)  # Core profile
        glfw.window_hint(glfw.RESIZABLE, True)              # Cho phép thay đổi kích thước
        glfw.window_hint(glfw.DEPTH_BITS, 16)               # Độ sâu buffer: 16 bit
        glfw.window_hint(glfw.DOUBLEBUFFER, True)           # Double buffering để tránh nhấp nháy
        
        # Tạo cửa sổ GLFW
        self.win = glfw.create_window(width, height, 'Shape Viewer - Assignment 1', None, None)
        if not self.win:
            glfw.terminate()
            raise RuntimeError("Không thể tạo cửa sổ GLFW")
        
        # Đặt context OpenGL cho cửa sổ hiện tại
        glfw.make_context_current(self.win)
        
        # Khởi tạo Trackball để điều khiển camera (xoay, zoom, pan bằng chuột)
        self.trackball = Trackball()
        self.mouse = (0, 0)     # Vị trí chuột hiện tại
        
        # ====================================================================
        # ĐĂNG KÝ CÁC HÀM XỬ LÝ SỰ KIỆN
        # ====================================================================
        glfw.set_key_callback(self.win, self.on_key)                    # Xử lý phím
        glfw.set_cursor_pos_callback(self.win, self.on_mouse_move)      # Xử lý di chuyển chuột
        glfw.set_scroll_callback(self.win, self.on_scroll)              # Xử lý cuộn chuột
        glfw.set_window_close_callback(self.win, self.on_window_close)  # Xử lý đóng cửa sổ
        
        # In thông tin OpenGL ra console
        print('OpenGL', GL.glGetString(GL.GL_VERSION).decode() + ', GLSL',
              GL.glGetString(GL.GL_SHADING_LANGUAGE_VERSION).decode() +
              ', Renderer', GL.glGetString(GL.GL_RENDERER).decode())
        
        # ====================================================================
        # CẤU HÌNH OPENGL
        # ====================================================================
        GL.glClearColor(0.2, 0.2, 0.3, 1.0)     # Màu nền xám xanh
        GL.glEnable(GL.GL_DEPTH_TEST)            # Bật kiểm tra độ sâu (z-buffer)
        GL.glDepthFunc(GL.GL_LESS)               # Vật gần hơn sẽ che vật xa hơn
        
        # ====================================================================
        # QUẢN LÝ HÌNH HỌC
        # ====================================================================
        self.shapes = {}                         # Dictionary chứa tất cả các hình
        self.current_shape = SHAPE_TRIANGLE      # Hình đang được chọn
        self.render_mode = RENDER_GOURAUD        # Chế độ render mặc định
        
        # Màu cho chế độ Flat shading (đỏ mặc định)
        self.flat_color = [0.8, 0.2, 0.2]
        
        # Tải tất cả các hình
        self._load_shapes()
    
    def _create_control_panel(self):
        """
        Tạo bảng điều khiển Tkinter với các thành phần:
        - Danh sách chọn hình 2D và 3D
        - Chế độ render (Flat, Gouraud, Phong, Wireframe)
        - Bộ chọn màu cho chế độ Flat
        - Hướng dẫn sử dụng chuột
        """
        # Tạo cửa sổ Tkinter chính
        self.root = tk.Tk()
        self.root.title("Control Panel")       # Tiêu đề cửa sổ
        self.root.geometry("320x800")          # Kích thước 320x800 pixel
        self.root.resizable(False, True)       # Chỉ cho phép thay đổi chiều cao
        
        # Các biến Tkinter để lưu trạng thái
        self.shape_var = tk.IntVar(value=SHAPE_TRIANGLE)    # Hình đang chọn
        self.render_var = tk.IntVar(value=RENDER_GOURAUD)   # Chế độ render
        self.flat_color_display = [0.8, 0.2, 0.2]           # Màu Flat (RGB 0-1)
        self.math_func = tk.StringVar(value="sin(sqrt(x*x + y*y))*0.5")  # Hàm toán học
        
        # ====================================================================
        # TẠO CANVAS CÓ THANH CUỘN (cho phép cuộn nếu nội dung dài)
        # ====================================================================
        main_canvas = tk.Canvas(self.root)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=main_canvas.yview)
        scrollable_frame = ttk.Frame(main_canvas)
        
        # Cập nhật vùng cuộn khi nội dung thay đổi
        scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )
        
        main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=scrollbar.set)
        
        # ====================================================================
        # KHUNG CHỌN HÌNH (Shape Selection)
        # ====================================================================
        shape_frame = ttk.LabelFrame(scrollable_frame, text="Shape Selection", padding=5)
        shape_frame.pack(fill="x", padx=10, pady=5)
        
        # --- Các hình 2D ---
        ttk.Label(shape_frame, text="2D Shapes:", font=('TkDefaultFont', 9, 'bold')).pack(anchor="w")
        for shape_id in [SHAPE_TRIANGLE, SHAPE_RECTANGLE, SHAPE_PENTAGON, SHAPE_HEXAGON,
                         SHAPE_CIRCLE, SHAPE_ELLIPSE, SHAPE_TRAPEZOID, SHAPE_STAR, SHAPE_ARROW]:
            ttk.Radiobutton(shape_frame, text=SHAPE_NAMES[shape_id], 
                           variable=self.shape_var, value=shape_id,
                           command=self._on_shape_change).pack(anchor="w", padx=10)
        
        ttk.Separator(shape_frame, orient='horizontal').pack(fill='x', pady=5)
        
        # --- Các hình 3D ---
        ttk.Label(shape_frame, text="3D Shapes:", font=('TkDefaultFont', 9, 'bold')).pack(anchor="w")
        for shape_id in [SHAPE_CUBE, SHAPE_SPHERE, SHAPE_CYLINDER, SHAPE_CONE, 
                         SHAPE_TRUNCATED_CONE, SHAPE_TETRAHEDRON, SHAPE_TORUS, SHAPE_PRISM]:
            ttk.Radiobutton(shape_frame, text=SHAPE_NAMES[shape_id], 
                           variable=self.shape_var, value=shape_id,
                           command=self._on_shape_change).pack(anchor="w", padx=10)
        
        ttk.Separator(shape_frame, orient='horizontal').pack(fill='x', pady=5)
        
        # --- Bề mặt toán học ---
        ttk.Label(shape_frame, text="Math Surface:", font=('TkDefaultFont', 9, 'bold')).pack(anchor="w")
        ttk.Radiobutton(shape_frame, text=SHAPE_NAMES[SHAPE_MATH_SURFACE], 
                       variable=self.shape_var, value=SHAPE_MATH_SURFACE,
                       command=self._on_shape_change).pack(anchor="w", padx=10)
        
        # Ô nhập hàm toán học z = f(x, y)
        func_frame = ttk.Frame(shape_frame)
        func_frame.pack(fill="x", padx=10, pady=2)
        ttk.Label(func_frame, text="z = f(x,y):").pack(side="left")
        self.func_entry = ttk.Entry(func_frame, textvariable=self.math_func, width=20)
        self.func_entry.pack(side="left", padx=5)
        ttk.Button(func_frame, text="Apply", command=self._update_math_surface).pack(side="left")
        
        ttk.Separator(shape_frame, orient='horizontal').pack(fill='x', pady=5)
        
        # --- Import file OBJ ---
        ttk.Label(shape_frame, text="Import Model:", font=('TkDefaultFont', 9, 'bold')).pack(anchor="w")
        ttk.Radiobutton(shape_frame, text=SHAPE_NAMES[SHAPE_OBJ_MODEL], 
                       variable=self.shape_var, value=SHAPE_OBJ_MODEL,
                       command=self._on_shape_change).pack(anchor="w", padx=10)
        
        # Nút tải file OBJ
        import_frame = ttk.Frame(shape_frame)
        import_frame.pack(fill="x", padx=10, pady=2)
        ttk.Button(import_frame, text="Load OBJ...", command=self._load_obj_file).pack(side="left", padx=2)
        
        # ====================================================================
        # KHUNG CHẾ ĐỘ RENDER (Rendering Mode)
        # ====================================================================
        render_frame = ttk.LabelFrame(scrollable_frame, text="Rendering Mode", padding=10)
        render_frame.pack(fill="x", padx=10, pady=5)
        
        # Các tùy chọn chế độ render
        ttk.Radiobutton(render_frame, text="Flat Color",       # Màu đơn sắc
                       variable=self.render_var, value=RENDER_FLAT,
                       command=self._on_render_change).pack(anchor="w")
        ttk.Radiobutton(render_frame, text="Gouraud Shading",  # Shading Gouraud
                       variable=self.render_var, value=RENDER_GOURAUD,
                       command=self._on_render_change).pack(anchor="w")
        ttk.Radiobutton(render_frame, text="Phong Shading",    # Shading Phong
                       variable=self.render_var, value=RENDER_PHONG,
                       command=self._on_render_change).pack(anchor="w")
        ttk.Radiobutton(render_frame, text="Texture Mapping",  # Ánh xạ texture
                       variable=self.render_var, value=RENDER_TEXTURE,
                       command=self._on_render_change).pack(anchor="w")
        ttk.Radiobutton(render_frame, text="Wireframe",        # Khung dây
                       variable=self.render_var, value=RENDER_WIREFRAME,
                       command=self._on_render_change).pack(anchor="w")
        
        # ====================================================================
        # KHUNG CHỌN MÀU (Color Picker cho chế độ Flat)
        # ====================================================================
        color_frame = ttk.LabelFrame(scrollable_frame, text="Flat Color", padding=10)
        color_frame.pack(fill="x", padx=10, pady=5)
        
        # Nút chọn màu - hiển thị màu hiện tại làm nền
        self.color_btn = tk.Button(color_frame, text="Choose Color", 
                                   command=self._choose_color,
                                   bg=self._rgb_to_hex(self.flat_color_display),
                                   width=20)
        self.color_btn.pack()
        
        # ====================================================================
        # KHUNG TẢI TEXTURE (Texture Loading)
        # ====================================================================
        texture_frame = ttk.LabelFrame(scrollable_frame, text="Texture Mapping", padding=10)
        texture_frame.pack(fill="x", padx=10, pady=5)
        
        # Nút tải texture
        ttk.Button(texture_frame, text="Load Texture Image...", 
                  command=self._load_texture).pack(fill="x", pady=2)
        
        # Label hiển thị tên file texture đã tải
        self.texture_label = ttk.Label(texture_frame, text="No texture loaded", 
                                       wraplength=280)
        self.texture_label.pack(fill="x", pady=2)
        
        # ====================================================================
        # KHUNG HƯỚNG DẪN SỬ DỤNG (Controls)
        # ====================================================================
        inst_frame = ttk.LabelFrame(scrollable_frame, text="Controls", padding=10)
        inst_frame.pack(fill="x", padx=10, pady=5)
        
        instructions = [
            "Left-click + drag: Rotate",    # Chuột trái + kéo: Xoay
            "Right-click + drag: Pan",      # Chuột phải + kéo: Di chuyển
            "Scroll: Zoom",                 # Cuộn: Phóng to/thu nhỏ
            "ESC/Q: Quit"                   # ESC hoặc Q: Thoát
        ]
        
        for inst in instructions:
            ttk.Label(inst_frame, text=inst).pack(anchor="w")
        
        # Đóng gói scrollbar và canvas
        scrollbar.pack(side="right", fill="y")
        main_canvas.pack(side="left", fill="both", expand=True)
        
        # Kích hoạt cuộn bằng con lăn chuột
        def _on_mousewheel(event):
            main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        main_canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Xử lý khi đóng bảng điều khiển
        self.root.protocol("WM_DELETE_WINDOW", self._on_panel_close)
    
    def _rgb_to_hex(self, rgb):
        """
        Chuyển đổi màu RGB (0-1) sang mã hex (#RRGGBB)
        Ví dụ: [1.0, 0.0, 0.0] -> "#ff0000" (đỏ)
        """
        r = int(rgb[0] * 255)
        g = int(rgb[1] * 255)
        b = int(rgb[2] * 255)
        return f"#{r:02x}{g:02x}{b:02x}"
    
    def _on_shape_change(self):
        """Xử lý khi người dùng chọn hình khác"""
        self.current_shape = self.shape_var.get()
    
    def _on_render_change(self):
        """Xử lý khi người dùng chọn chế độ render khác"""
        self.render_mode = self.render_var.get()
    
    def _choose_color(self):
        """
        Mở hộp thoại chọn màu và cập nhật màu Flat
        """
        color = colorchooser.askcolor(
            initialcolor=self._rgb_to_hex(self.flat_color_display),
            title="Choose Flat Color"
        )
        if color[0]:    # Nếu người dùng không hủy
            # Chuyển từ RGB 0-255 sang RGB 0-1
            self.flat_color_display = [c/255.0 for c in color[0]]
            self.flat_color = self.flat_color_display.copy()
            # Cập nhật màu nền của nút
            self.color_btn.config(bg=color[1])
    
    def _load_texture(self):
        """
        Mở hộp thoại chọn file ảnh và tải texture cho hình hiện tại
        Hỗ trợ các định dạng: PNG, JPG, JPEG, BMP
        """
        filepath = filedialog.askopenfilename(
            title="Select Texture Image",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.bmp"),
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg *.jpeg"),
                ("BMP files", "*.bmp"),
                ("All files", "*.*")
            ]
        )
        if filepath:
            glfw.make_context_current(self.win)
            # Tải texture cho hình hiện tại
            if self.current_shape in self.shapes:
                try:
                    self.shapes[self.current_shape].load_texture(filepath)
                    # Cập nhật label hiển thị tên file
                    filename = os.path.basename(filepath)
                    self.texture_label.config(text=f"Loaded: {filename}")
                    # Tự động chuyển sang chế độ Texture
                    self.render_mode = RENDER_TEXTURE
                    self.render_var.set(RENDER_TEXTURE)
                except Exception as e:
                    self.texture_label.config(text=f"Error: {str(e)}")
    
    def _on_panel_close(self):
        """Xử lý khi đóng bảng điều khiển - thoát chương trình"""
        self.running = False
        self.root.destroy()
    
    def _update_panel_from_viewer(self):
        """Đồng bộ trạng thái GUI từ viewer (khi thay đổi bằng phím tắt)"""
        self.shape_var.set(self.current_shape)
        self.render_var.set(self.render_mode)
    
    def _update_math_surface(self):
        """
        Cập nhật bề mặt toán học với hàm mới từ ô nhập
        Ví dụ: sin(sqrt(x*x + y*y))*0.5
        """
        func_str = self.math_func.get()
        if SHAPE_MATH_SURFACE in self.shapes:
            glfw.make_context_current(self.win)
            self.shapes[SHAPE_MATH_SURFACE].update_function(func_str)
            self.current_shape = SHAPE_MATH_SURFACE
            self.shape_var.set(SHAPE_MATH_SURFACE)
    
    def _load_obj_file(self):
        """
        Mở hộp thoại chọn file và tải model OBJ
        """
        filepath = filedialog.askopenfilename(
            title="Select OBJ File",
            filetypes=[("OBJ files", "*.obj"), ("All files", "*.*")]
        )
        if filepath:
            glfw.make_context_current(self.win)
            shader_dir = os.path.dirname(os.path.abspath(__file__))
            vert_shader = os.path.join(shader_dir, "shader.vert")
            frag_shader = os.path.join(shader_dir, "shader.frag")
            # Tạo đối tượng OBJModel3D mới với file được chọn
            self.shapes[SHAPE_OBJ_MODEL] = OBJModel3D(vert_shader, frag_shader, filepath).setup()
            self.current_shape = SHAPE_OBJ_MODEL
            self.shape_var.set(SHAPE_OBJ_MODEL)
    
    def _load_shapes(self):
        """
        Tải tất cả các hình học có sẵn
        Mỗi hình cần vertex shader và fragment shader để render
        """
        # Lấy đường dẫn thư mục chứa shader
        shader_dir = os.path.dirname(os.path.abspath(__file__))
        vert_shader = os.path.join(shader_dir, "shader.vert")   # Vertex shader
        frag_shader = os.path.join(shader_dir, "shader.frag")   # Fragment shader
        
        # ====================================================================
        # TẢI CÁC HÌNH 2D
        # ====================================================================
        self.shapes[SHAPE_TRIANGLE] = Triangle2D(vert_shader, frag_shader).setup()
        self.shapes[SHAPE_RECTANGLE] = Rectangle2D(vert_shader, frag_shader).setup()
        self.shapes[SHAPE_PENTAGON] = Pentagon2D(vert_shader, frag_shader).setup()
        self.shapes[SHAPE_HEXAGON] = Hexagon2D(vert_shader, frag_shader).setup()
        self.shapes[SHAPE_CIRCLE] = Circle2D(vert_shader, frag_shader).setup()
        self.shapes[SHAPE_ELLIPSE] = Ellipse2D(vert_shader, frag_shader).setup()
        self.shapes[SHAPE_TRAPEZOID] = Trapezoid2D(vert_shader, frag_shader).setup()
        self.shapes[SHAPE_STAR] = Star2D(vert_shader, frag_shader).setup()
        self.shapes[SHAPE_ARROW] = Arrow2D(vert_shader, frag_shader).setup()
        
        # ====================================================================
        # TẢI CÁC HÌNH 3D
        # ====================================================================
        self.shapes[SHAPE_CUBE] = Cube3D(vert_shader, frag_shader).setup()
        self.shapes[SHAPE_SPHERE] = Sphere3D(vert_shader, frag_shader).setup()
        self.shapes[SHAPE_CYLINDER] = Cylinder3D(vert_shader, frag_shader).setup()
        self.shapes[SHAPE_CONE] = Cone3D(vert_shader, frag_shader).setup()
        self.shapes[SHAPE_TRUNCATED_CONE] = TruncatedCone3D(vert_shader, frag_shader).setup()
        self.shapes[SHAPE_TETRAHEDRON] = Tetrahedron3D(vert_shader, frag_shader).setup()
        self.shapes[SHAPE_TORUS] = Torus3D(vert_shader, frag_shader).setup()
        self.shapes[SHAPE_PRISM] = Prism3D(vert_shader, frag_shader).setup()
        self.shapes[SHAPE_MATH_SURFACE] = MathSurface3D(vert_shader, frag_shader).setup()
        
        # Model OBJ sẽ được tải khi người dùng chọn file
        # Khởi tạo với model rỗng mặc định
        self.shapes[SHAPE_OBJ_MODEL] = OBJModel3D(vert_shader, frag_shader).setup()
    
    def run(self):
        """
        VÒNG LẶP RENDER CHÍNH
        Chạy liên tục cho đến khi người dùng đóng cửa sổ
        """
        while not glfw.window_should_close(self.win) and self.running:
            # ================================================================
            # XỬ LÝ SỰ KIỆN TKINTER (bảng điều khiển)
            # ================================================================
            try:
                self.root.update_idletasks()    # Xử lý các tác vụ GUI đang chờ
                self.root.update()              # Cập nhật giao diện
            except tk.TclError:
                break   # Thoát nếu cửa sổ Tkinter bị đóng
            
            # Xử lý sự kiện GLFW (chuột, bàn phím)
            glfw.poll_events()
            
            # ================================================================
            # XÓA BUFFER VÀ CHUẨN BỊ VẼ
            # ================================================================
            # Xóa buffer màu và buffer độ sâu
            GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)
            
            # Thiết lập chế độ vẽ polygon
            if self.render_mode == RENDER_WIREFRAME:
                # Chế độ wireframe: chỉ vẽ đường viền
                GL.glPolygonMode(GL.GL_FRONT_AND_BACK, GL.GL_LINE)
            else:
                # Chế độ bình thường: vẽ đầy đủ bề mặt
                GL.glPolygonMode(GL.GL_FRONT_AND_BACK, GL.GL_FILL)
            
            # ================================================================
            # TÍNH TOÁN MA TRẬN VIEW VÀ PROJECTION
            # ================================================================
            win_size = glfw.get_window_size(self.win)
            # Ma trận view: vị trí và hướng camera (từ trackball)
            view = self.trackball.view_matrix()
            # Ma trận projection: phép chiếu phối cảnh
            projection = self.trackball.projection_matrix(win_size)
            
            # ================================================================
            # VẼ HÌNH ĐANG ĐƯỢC CHỌN
            # ================================================================
            if self.current_shape in self.shapes:
                flat_color = np.array(self.flat_color, dtype=np.float32)
                # Gọi phương thức draw với các tham số:
                # - projection: ma trận chiếu
                # - view: ma trận view (camera)
                # - model: ma trận model (None = identity)
                # - render_mode: chế độ render
                # - flat_color: màu cho chế độ Flat
                self.shapes[self.current_shape].draw(
                    projection, view, None, 
                    self.render_mode, flat_color
                )
            
            # Hoán đổi buffer (double buffering) để hiển thị frame mới
            glfw.swap_buffers(self.win)
        
        # Dọn dẹp tài nguyên khi thoát
        self.cleanup()
    
    def on_key(self, _win, key, _scancode, action, _mods):
        """
        Xử lý sự kiện bàn phím
        - ESC hoặc Q: Thoát chương trình
        - W: Bật/tắt chế độ Wireframe
        """
        if action == glfw.PRESS or action == glfw.REPEAT:
            # Thoát khi nhấn ESC hoặc Q
            if key == glfw.KEY_ESCAPE or key == glfw.KEY_Q:
                glfw.set_window_should_close(self.win, True)
            
            # Bật/tắt Wireframe khi nhấn W
            if key == glfw.KEY_W:
                if self.render_mode != RENDER_WIREFRAME:
                    self.render_mode = RENDER_WIREFRAME
                else:
                    self.render_mode = RENDER_GOURAUD
                # Cập nhật GUI để đồng bộ
                self._update_panel_from_viewer()
    
    def on_mouse_move(self, win, xpos, ypos):
        """
        Xử lý sự kiện di chuyển chuột
        - Chuột trái + kéo: Xoay camera (Trackball rotation)
        - Chuột phải + kéo: Di chuyển camera (Pan)
        """
        old = self.mouse  # Vị trí chuột trước đó
        # Chuyển đổi tọa độ y (GLFW: gốc trên-trái, OpenGL: gốc dưới-trái)
        self.mouse = (xpos, glfw.get_window_size(win)[1] - ypos)
        
        # Xoay camera khi giữ chuột trái
        if glfw.get_mouse_button(win, glfw.MOUSE_BUTTON_LEFT):
            self.trackball.drag(old, self.mouse, glfw.get_window_size(win))
        # Di chuyển camera khi giữ chuột phải
        if glfw.get_mouse_button(win, glfw.MOUSE_BUTTON_RIGHT):
            self.trackball.pan(old, self.mouse)
    
    def on_scroll(self, win, _deltax, deltay):
        """
        Xử lý sự kiện cuộn chuột - Zoom camera
        deltay > 0: Phóng to
        deltay < 0: Thu nhỏ
        """
        self.trackball.zoom(deltay, glfw.get_window_size(win)[1])
    
    def on_window_close(self, win):
        """Xử lý khi đóng cửa sổ GLFW"""
        self.running = False
    
    def cleanup(self):
        """
        Dọn dẹp tài nguyên trước khi thoát
        - Hủy cửa sổ Tkinter
        """
        try:
            self.root.destroy()
        except:
            pass


# ============================================================================
# ĐIỂM VÀO CHÍNH CỦA CHƯƠNG TRÌNH
# ============================================================================
def main():
    """
    Hàm main - Khởi tạo và chạy Viewer
    """
    viewer = Viewer()       # Tạo đối tượng Viewer
    viewer.run()            # Chạy vòng lặp render
    glfw.terminate()        # Giải phóng tài nguyên GLFW


# Chạy hàm main nếu file được thực thi trực tiếp
if __name__ == '__main__':
    main()
