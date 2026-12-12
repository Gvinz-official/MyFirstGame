shader_type spatial;
render_mode cull_disabled;
// Лоскуты и нити The Hollow: тёмная рваная ткань/кожа, двусторонняя. Низ полос медленно раскачивается
// (UV.y = 0 у крепления, 1 на свободном конце), как в неподвижном воздухе подвала.

uniform vec3 cloth_color : source_color = vec3(0.07, 0.068, 0.075);
uniform vec3 rim_color : source_color = vec3(0.5, 0.56, 0.68);
uniform float rim_strength : hint_range(0.0, 2.0) = 0.18;
uniform float sway : hint_range(0.0, 0.1) = 0.025;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

varying vec3 local_pos;

void vertex() {
	local_pos = VERTEX;
	float free_end = UV.y * UV.y;
	float phase = VERTEX.x * 7.0 + VERTEX.y * 3.0;
	VERTEX.x += sin(TIME * 0.9 + phase) * sway * free_end;
	VERTEX.z += cos(TIME * 0.7 + phase * 1.3) * sway * 0.7 * free_end;
}

void fragment() {
	float grain = hash(floor(local_pos.xy * 300.0) + floor(local_pos.z * 300.0));
	vec3 base = cloth_color * mix(0.7, 1.15, grain);
	base *= mix(1.0, 0.55, UV.y);   // концы грязнее и темнее
	ALBEDO = base * COLOR.rgb;
	ROUGHNESS = 0.9;
	SPECULAR = 0.2;
	float rim = pow(1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 3.0);
	EMISSION = rim_color * rim * rim_strength * COLOR.r;
}
