#version 330 core

precision mediump float;

in vec2 fragTexCoord;

uniform sampler2D textTexture;
uniform vec3 textColor;

out vec4 out_color;

void main() {
    vec4 texColor = texture(textTexture, fragTexCoord);
    // Use texture alpha for transparency
    if (texColor.a < 0.1)
        discard;
    out_color = vec4(textColor, texColor.a);
}
