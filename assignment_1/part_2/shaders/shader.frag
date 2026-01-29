#version 330 core

precision mediump float;

// Inputs from vertex shader
in vec3 frag_color;
in vec3 normal_interp;
in vec3 vert_pos;
in vec3 color_interp;

// Uniforms
uniform int render_mode;  // 0=flat, 1=gouraud, 2=phong
uniform vec3 light_pos;
uniform float shininess;

// Output
out vec4 out_color;

void main() {
    if (render_mode == 2) {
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
        out_color = vec4(final_color, 1.0);
    } else {
        // For flat, gouraud - use pre-computed color
        out_color = vec4(frag_color, 1.0);
    }
}
