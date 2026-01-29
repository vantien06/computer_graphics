#version 330 core

precision mediump float;

// Inputs from vertex shader
in vec3 frag_color;
in vec3 normal_interp;
in vec3 vert_pos;
in vec3 color_interp;
in vec2 tex_coord;

// Uniforms
uniform int mode;  // 0=flat, 1=gouraud, 2=phong, 3=wireframe, 4=texture
uniform vec3 light_pos;
uniform float shininess;
uniform mat3 K_materials;
uniform mat3 I_light;
uniform sampler2D texture_diffuse;

// Output
out vec4 out_color;

void main() {
    if (mode == 2) {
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
    } else if (mode == 4) {
        // Texture mapping with lighting
        vec3 tex_color = texture(texture_diffuse, tex_coord).rgb;
        
        // Apply Phong lighting to textured surface
        vec3 N = normalize(normal_interp);
        vec3 L = normalize(light_pos - vert_pos);
        vec3 V = normalize(-vert_pos);
        vec3 R = reflect(-L, N);
        
        float diff = max(dot(N, L), 0.0);
        float spec = pow(max(dot(R, V), 0.0), shininess);
        
        vec3 ambient = 0.2 * tex_color;
        vec3 diffuse = diff * tex_color;
        vec3 specular = spec * vec3(1.0, 1.0, 1.0);
        
        vec3 final_color = ambient + diffuse + 0.3 * specular;
        out_color = vec4(final_color, 1.0);
    } else {
        // For flat, gouraud, and wireframe - use pre-computed color
        out_color = vec4(frag_color, 1.0);
    }
}
