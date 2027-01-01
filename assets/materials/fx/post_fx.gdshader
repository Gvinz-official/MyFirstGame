shader_type canvas_item;
// Пост-обработка всей игры: цветокоррекция двух реальностей, виньетка, зерно плёнки,
// хроматическая аберрация по краям и мягкое свечение светлых мест в воспоминании.
// Напряжение (погоня, The Hollow рядом) сужает картинку, краснит края и усиливает аберрацию.

uniform sampler2D screen_tex : hint_screen_texture, filter_linear;
uniform float memory_mix : hint_range(0.0, 1.0) = 0.0;   // 0 — REALITY, 1 — MEMORY
uniform float tension : hint_range(0.0, 1.0) = 0.0;
uniform float pulse : hint_range(0.0, 1.0) = 0.0;        // удар сердца при сильном напряжении
uniform float grain = 0.045;
uniform float aberration = 0.003;
uniform float vignette = 0.34;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

vec3 saturation(vec3 c, float s) {
	float l = dot(c, vec3(0.299, 0.587, 0.114));
	return mix(vec3(l), c, s);
}

// Настоящие цвета приглушены: насыщенность выше ~55 % мягко сжимается (ничто в природе не ярче 60 %).
vec3 chroma_limit(vec3 c, float knee) {
	float l = dot(c, vec3(0.299, 0.587, 0.114));
	float mx = max(c.r, max(c.g, c.b));
	float mn = min(c.r, min(c.g, c.b));
	float sat = (mx - mn) / max(mx, 1e-4);
	float target = sat <= knee ? sat : knee + (1.0 - knee) * (1.0 - exp(-(sat - knee) / (1.0 - knee))) * 0.45;
	float k = sat > 1e-4 ? target / sat : 1.0;
	return mix(vec3(l), c, k);
}

vec3 s_curve(vec3 c, float amount) {
	c = clamp(c, 0.0, 1.0);
	return mix(c, c * c * (3.0 - 2.0 * c), amount);
}

void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 d = uv - 0.5;
	float r2 = dot(d, d);
	float ab = aberration * (1.0 + tension * 2.5 + pulse) * r2 * 4.0;
	vec3 col;
	col.r = texture(screen_tex, uv + d * ab).r;
	col.g = texture(screen_tex, uv).g;
	col.b = texture(screen_tex, uv - d * ab).b;

	// Воспоминание светится: светлые места мягко расплываются.
	if (memory_mix > 0.001) {
		vec2 px = SCREEN_PIXEL_SIZE * 6.0;
		vec3 blur = texture(screen_tex, uv + px).rgb + texture(screen_tex, uv - px).rgb
			+ texture(screen_tex, uv + vec2(px.x, -px.y)).rgb + texture(screen_tex, uv + vec2(-px.x, px.y)).rgb;
		blur *= 0.25;
		col += max(blur - 0.6, vec3(0.0)) * 0.7 * memory_mix;
	}

	// REALITY: холодно, приглушённо, контрастно; тени уходят в сине-зелёный.
	float lum = dot(col, vec3(0.333));
	vec3 real_c = saturation(col, 0.72) * vec3(0.93, 1.0, 1.07);
	real_c += vec3(0.0, 0.01, 0.022) * (1.0 - lum);
	real_c = pow(max(real_c, vec3(0.0)), vec3(0.9));  // чуть приподнять тени, чтобы тьма читалась
	real_c = s_curve(real_c, 0.15);
	// MEMORY: тепло, мягко, как вечерний свет на старой плёнке. Тёмное остаётся тёмным:
	// точка чёрного опущена, экспозиция вечерняя, без молочной пелены.
	vec3 mem_c = saturation(col, 0.92) * vec3(1.06, 1.0, 0.9);
	mem_c = max(mem_c - vec3(0.07), vec3(0.0)) / 0.93;
	mem_c = pow(mem_c, vec3(1.12)) * 0.86;
	mem_c = s_curve(mem_c, 0.22);
	col = mix(real_c, mem_c, memory_mix);
	col = chroma_limit(col, 0.5);

	// Виньетка: в напряжении и на ударах сердца сужается и краснеет.
	float edge = smoothstep(0.25, 0.85, length(d) * (1.0 + tension * 0.3 + pulse * 0.12));
	col *= 1.0 - edge * clamp(vignette + tension * 0.35 + pulse * 0.2, 0.0, 1.0);
	col = mix(col, col * vec3(1.25, 0.75, 0.75), tension * 0.35 * edge);

	// Зерно плёнки.
	float n = hash(floor(uv * vec2(1280.0, 720.0)) + fract(TIME * 7.13) * 91.7) - 0.5;
	col += n * grain * (1.0 - 0.6 * dot(col, vec3(0.333)));
	COLOR = vec4(col, 1.0);
}
