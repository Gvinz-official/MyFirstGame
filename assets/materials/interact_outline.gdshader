// Лёгкий контур предмета, на который смотрит игрок (можно взаимодействовать).
// «Вывернутая оболочка»: меш рисуется ещё раз чуть раздутым, только задние грани.
shader_type spatial;
render_mode unshaded, cull_front, depth_draw_never, blend_mix, shadows_disabled;

uniform vec4 outline_color : source_color = vec4(1.0, 0.93, 0.75, 0.6);
// Толщина в метрах мира (не зависит от масштаба модели).
uniform float width = 0.012;

void vertex() {
	float s = max(length(MODEL_MATRIX[0].xyz), 0.0001);
	VERTEX += NORMAL * (width / s);
}

void fragment() {
	ALBEDO = outline_color.rgb;
	ALPHA = outline_color.a * (0.8 + 0.2 * sin(TIME * 3.0));
}
