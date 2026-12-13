shader_type canvas_item;
// Переход между реальностями: волна от центра, расслоение цвета и тёплый/холодный оттенок по краям.
// strength 1 → 0 за ~0.8 с: мир «плывёт» и успокаивается. Работает в Compatibility.

uniform sampler2D screen_tex : hint_screen_texture, filter_linear;
uniform float strength : hint_range(0.0, 1.0) = 0.0;
uniform vec4 tint : source_color = vec4(1.0, 0.85, 0.6, 1.0);

void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 c = uv - 0.5;
	float d = length(c);
	vec2 dir = c / max(d, 0.0001);
	float wave = sin(d * 38.0 - TIME * 14.0) * 0.014 * strength * smoothstep(0.0, 0.25, d);
	vec2 offs = dir * wave;
	float ca = 0.012 * strength;
	vec3 col;
	col.r = texture(screen_tex, uv + offs + c * ca).r;
	col.g = texture(screen_tex, uv + offs).g;
	col.b = texture(screen_tex, uv + offs - c * ca).b;
	float vig = smoothstep(0.25, 0.8, d);
	col = mix(col, tint.rgb, clamp(strength * (0.25 + vig * 0.55), 0.0, 1.0));
	COLOR = vec4(col, 1.0);
}
