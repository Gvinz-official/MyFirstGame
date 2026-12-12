shader_type canvas_item;
// Фон главного меню: лёгкое затемнение и обесцвечивание, виньетка, затемнение слева под кнопки
// и тонкие косые струи дождя поверх картинки.

uniform float desaturate : hint_range(0.0, 1.0) = 0.25;
uniform float darken : hint_range(0.0, 1.0) = 0.12;
uniform float left_shade : hint_range(0.0, 1.0) = 0.35;
uniform float rain_amount : hint_range(0.0, 1.0) = 0.35;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float rain(vec2 uv, float scale, float speed, float t) {
	vec2 p = uv * vec2(scale, scale * 0.12);
	p.x += p.y * 0.9;           // наклон струй
	p.y += t * speed;
	vec2 cell = floor(p);
	vec2 f = fract(p);
	float h = hash(cell);
	float streak = smoothstep(0.035, 0.0, abs(f.x - h)) * smoothstep(0.0, 0.3, f.y) * smoothstep(1.0, 0.6, f.y);
	return streak * step(0.72, hash(cell + 7.3));
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float lum = dot(c.rgb, vec3(0.299, 0.587, 0.114));
	c.rgb = mix(c.rgb, vec3(lum), desaturate) * (1.0 - darken);
	vec2 d = UV - vec2(0.5);
	c.rgb *= 1.0 - smoothstep(0.35, 0.85, length(d * vec2(1.0, 1.25))) * 0.55;
	c.rgb *= 1.0 - (1.0 - smoothstep(0.0, 0.45, UV.x)) * left_shade;
	float r = rain(UV, 90.0, 1.6, TIME) + rain(UV + 0.37, 140.0, 2.3, TIME) * 0.6;
	c.rgb += vec3(0.55, 0.6, 0.68) * r * rain_amount * 0.35;
	COLOR = c;
}
