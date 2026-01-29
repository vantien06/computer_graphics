#version 330 core

// Input attributes
layout(location = 0) in vec3 position;
layout(location = 1) in vec3 color;
layout(location = 2) in vec3 normal;

// Uniforms
uniform mat4 projection;
uniform mat4 view;
uniform mat4 model;
uniform int render_mode;  // 0=flat, 1=gouraud, 2=phong
uniform vec3 flat_color;
uniform vec3 light_pos;
uniform float shininess;

// Outputs to fragment shader
out vec3 frag_color;
out vec3 normal_interp;
out vec3 vert_pos;
out vec3 color_interp;

void main() {
    mat4 modelview = view * model;
    vec4 vert_pos4 = modelview * vec4(position, 1.0);
    vert_pos = vec3(vert_pos4) / vert_pos4.w;
    
    // Normal transformation
    mat3 normal_matrix = transpose(inverse(mat3(modelview)));
    normal_interp = normalize(normal_matrix * normal);
    
    color_interp = color;
    
    // Calculate color based on render mode
    if (render_mode == 0) {
        // Flat color
        frag_color = flat_color;
    } else if (render_mode == 1) {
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
    } else if (render_mode == 2) {
        // Phong shading - pass color to fragment shader
        frag_color = color;
    } else {
        // Wireframe - use vertex color
        frag_color = color;
    }
    
    gl_Position = projection * vert_pos4;
}
