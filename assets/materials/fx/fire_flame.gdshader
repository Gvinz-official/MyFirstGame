shader_type spatial;
// Язык пламени на плоскости, всегда повёрнутой к камере вокруг оси Y.
// Форма — «капля», края рвёт шум, который течёт вверх. Работает в Compatibility.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;

uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
uniform float speed = 0.45;
uniform float intensity = 2.4;
uniform vec4 color_core : source_color = vec4(1.0, 0.92, 0.6, 1.0);
uniform vec4 color_mid : source_color = vec4(1.0, 0.45, 0.08, 1.0);
uniform vec4 color_edge : source_color = vec4(0.55, 0.07, 0.02, 1.0);

varying float v_seed;

void vertex() {
	v_seed = fract(sin(dot(MODEL_MATRIX[3].xz, vec2(12.9898, 78.233))) * 43758.5453) * 10.0;
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
		vec4(normalize(cross(vec3(0.0, 1.0, 0.0), INV_VIEW_MATRIX[2].xyz)), 0.0),
		vec4(0.0, 1.0, 0.0, 0.0),
		vec4(normalize(cross(INV_VIEW_MATRIX[0].xyz, vec3(0.0, 1.0, 0.0))), 0.0),
		MODEL_MATRIX[3]);
	MODELVIEW_MATRIX = MODELVIEW_MATRIX * mat4(
		vec4(length(MODEL_MATRIX[0].xyz), 0.0, 0.0, 0.0),
		vec4(0.0, length(MODEL_MATRIX[1].xyz), 0.0, 0.0),
		vec4(0.0, 0.0, length(MODEL_MATRIX[2].xyz), 0.0),
		vec4(0.0, 0.0, 0.0, 1.0));
	MODELVIEW_NORMAL_MATRIX = mat3(MODELVIEW_MATRIX);
}

void fragment() {
	float h = 1.0 - UV.y;                       // 0 — низ, 1 — верх
	float t = TIME * speed + v_seed;
	float n1 = texture(noise_tex, vec2(UV.x * 1.1 + v_seed, UV.y * 0.9 + t)).r;
	float n2 = texture(noise_tex, vec2(UV.x * 2.4 - v_seed * 0.7, UV.y * 1.9 + t * 1.7)).r;
	float n = n1 * 0.62 + n2 * 0.38;
	float x = (UV.x - 0.5) * 2.0 + (n - 0.5) * 0.75 * h;
	float width = mix(0.9, 0.04, pow(h, 0.85));
	float shape = 1.0 - smoothstep(width * 0.45, width, abs(x));
	shape *= smoothstep(0.0, 0.15, h);
	float flame = clamp(shape * (n * 1.5 - h * 0.95 + 0.3), 0.0, 1.0);
	vec3 col = mix(color_edge.rgb, color_mid.rgb, smoothstep(0.1, 0.45, flame));
	col = mix(col, color_core.rgb, smoothstep(0.5, 0.88, flame));
	ALBEDO = col * intensity * flame;
	ALPHA = flame;
}
