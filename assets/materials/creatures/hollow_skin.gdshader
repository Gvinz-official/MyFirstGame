shader_type spatial;
// Кожа The Hollow: почти чёрная, влажная, с затенением из запечённого AO (цвет вершин),
// холодный ободок по силуэту (фигура читается в темноте) и редкие резкие «подёргивания» поверхности.

uniform vec3 skin_color : source_color = vec3(0.2, 0.185, 0.175);
uniform vec3 vein_color : source_color = vec3(0.08, 0.065, 0.06);
uniform vec3 rim_color : source_color = vec3(0.55, 0.62, 0.75);
uniform float rim_strength : hint_range(0.0, 2.0) = 0.25;
uniform float twitch_strength : hint_range(0.0, 0.05) = 0.012;

float hash(float n) { return fract(sin(n) * 43758.5453); }

float noise3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float n = i.x + i.y * 57.0 + i.z * 113.0;
	return mix(mix(mix(hash(n), hash(n + 1.0), f.x), mix(hash(n + 57.0), hash(n + 58.0), f.x), f.y),
			   mix(mix(hash(n + 113.0), hash(n + 114.0), f.x), mix(hash(n + 170.0), hash(n + 171.0), f.x), f.y), f.z);
}

varying vec3 local_pos;

void vertex() {
	local_pos = VERTEX;
	// Короткие судороги: примерно раз в 1.5 с на 0.12 с поверхность «дёргается» по нормали.
	float slot = floor(TIME / 1.5);
	float active = step(1.5 - 0.12, mod(TIME, 1.5)) * step(0.45, hash(slot));
	float n = noise3(VERTEX * 18.0 + slot * 7.0) - 0.5;
	VERTEX += NORMAL * n * twitch_strength * active * 2.0;
	// Медленное «дыхание» груди.
	float chest = smoothstep(1.2, 1.5, VERTEX.y) * (1.0 - smoothstep(1.55, 1.7, VERTEX.y));
	VERTEX += NORMAL * sin(TIME * 1.3) * 0.004 * chest;
}

void fragment() {
	// Тонкие прожилки: узкие гребни шума вместо пятен.
	float veins = (1.0 - smoothstep(0.0, 0.035, abs(noise3(local_pos * 22.0) - 0.5))) * 0.55;
	vec3 base = mix(skin_color, vein_color, veins);
	// Тёмные потёки и пятна, светлее на выступах.
	float blotch = noise3(local_pos * 6.0);
	base *= mix(0.7, 1.12, smoothstep(0.2, 0.8, blotch));
	// Волокнистая высохшая плоть: вытянутые по вертикали тяжи.
	float fib = noise3(local_pos * vec3(90.0, 7.0, 90.0));
	base *= mix(0.62, 1.18, fib);
	ALBEDO = base * COLOR.rgb * COLOR.rgb;
	// Сухая пепельная кожа с влажными пятнами.
	float wet = smoothstep(0.55, 0.75, noise3(local_pos * 12.0));
	ROUGHNESS = mix(0.9, 0.62, wet);
	SPECULAR = mix(0.2, 0.35, wet);
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = rim_color * rim * rim_strength * COLOR.r;
}
