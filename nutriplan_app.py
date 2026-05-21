import streamlit as st
import anthropic
import json

# ── Configuración de página ──────────────────────────────────────────────────
st.set_page_config(
    page_title="NutriPlan Pro",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Estilos ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.main { background: #F5F0E8; }
.block-container { padding-top: 1.5rem; max-width: 900px; }

.hdr { background: #2C3E2D; border-radius: 14px; padding: 20px 26px;
       display: flex; align-items: center; gap: 14px; margin-bottom: 20px; }
.hdr h1 { color: #FAFAF5; font-size: 1.7rem; margin: 0; }
.hdr p  { color: #A8C5A0; font-size: .85rem; margin: 0; }

.card { background: #FAFAF5; border-radius: 14px; padding: 20px;
        border: 1.5px solid #E8DDD0; margin-bottom: 14px; }
.section-title { font-weight: 700; font-size: .95rem; color: #2C3E2D;
                 margin: 12px 0 6px; }
.pill { display: inline-block; padding: 2px 9px; border-radius: 6px;
        font-size: .75rem; font-weight: 700; margin: 2px; }
.pill-cal  { background: #fff3e0; color: #e65100; }
.pill-pro  { background: #e8f5e9; color: #1b5e20; }
.pill-carb { background: #e3f2fd; color: #0d47a1; }
.pill-fat  { background: #fce4ec; color: #880e4f; }
.pill-fib  { background: #E8DDD0; color: #3A3A2E; }
.pill-na   { background: #e3f2fd; color: #0d47a1; }

.tbar { background: #2C3E2D; border-radius: 12px; padding: 12px 16px;
        display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 12px; }
.tbar-item { text-align: center; flex: 1; min-width: 70px; }
.tbar-val  { font-size: 1.15rem; font-weight: 700; color: #D4A853; }
.tbar-lbl  { font-size: .65rem; color: #A8C5A0; text-transform: uppercase; letter-spacing: .04em; }

.meal-hdr { display: flex; align-items: center; gap: 10px; padding: 10px 14px;
            border-radius: 10px 10px 0 0; cursor: pointer; }
.meal-block { border-radius: 12px; border: 1.5px solid #E8DDD0; margin-bottom: 10px; overflow: hidden; }
.meal-badge { font-size: .7rem; padding: 2px 8px; border-radius: 6px;
              font-weight: 700; background: #5C7A5C; color: #fff; }
.recipe-box { background: #F5F0E8; border-radius: 9px; padding: 12px; margin-top: 8px; }
.recipe-box h5 { font-weight: 700; font-size: .85rem; color: #5C7A5C; margin-bottom: 6px; }
.alrt-warn   { background: #fff8e1; border-left: 4px solid #D4A853; color: #7d5a00;
               border-radius: 8px; padding: 9px 13px; margin-bottom: 9px; }
.alrt-danger { background: #fdecea; border-left: 4px solid #C0392B; color: #7f1d1d;
               border-radius: 8px; padding: 9px 13px; margin-bottom: 9px; }
.alrt-info   { background: #e8f0fe; border-left: 4px solid #2980B9; color: #0d47a1;
               border-radius: 8px; padding: 9px 13px; margin-bottom: 9px; }
.alrt-ok     { background: #e8f5e9; border-left: 4px solid #5C7A5C; color: #1b5e20;
               border-radius: 8px; padding: 9px 13px; margin-bottom: 9px; }
div[data-testid="stButton"] button {
    border-radius: 10px; font-weight: 600; transition: all .2s;
}
div[data-testid="stSelectbox"] > div { border-radius: 10px; }
</style>
""", unsafe_allow_html=True)

# ── Constantes ───────────────────────────────────────────────────────────────
ACT_FACTORS = {
    "🪑 Sedentario (sin ejercicio)": 1.2,
    "🚶 Ligero (1-3 días/sem)": 1.375,
    "🏊 Moderado (3-5 días/sem)": 1.55,
    "🏋️ Activo (6-7 días/sem)": 1.725,
    "🔥 Muy activo (atleta)": 1.9,
}
DIET_OPTS = [
    "⚖️ Balanceada", "💪 Hiperproteica", "🔥 Hipocalórica", "🧂 Hiposódica",
    "🥑 Cetogénica", "🥗 Low-Carb", "🫒 Mediterránea",
    "🥦 Vegetariana", "🌱 Vegana", "❤️ DASH",
]
DIET_IDS = {
    "⚖️ Balanceada": "balanceada", "💪 Hiperproteica": "hiper_proteica",
    "🔥 Hipocalórica": "hipocalorica", "🧂 Hiposódica": "hiposodica",
    "🥑 Cetogénica": "keto", "🥗 Low-Carb": "low_carb",
    "🫒 Mediterránea": "mediterranea", "🥦 Vegetariana": "vegetariana",
    "🌱 Vegana": "vegana", "❤️ DASH": "dash",
}
GOAL_OPTS = [
    "⬇️ Bajar de peso", "💪 Ganar masa muscular", "⚖️ Mantener peso",
    "🏥 Mejorar salud general", "🏃 Rendimiento deportivo", "🔄 Recuperación",
]
RESTR_OPTS = [
    "🦐 Mariscos", "🍄 Champiñones", "🌭 Embutidos", "🧀 Quesos",
    "🥛 Lácteos", "🥚 Huevo", "🐷 Cerdo", "🐄 Res", "🍗 Pollo",
    "🌾 Gluten", "🥜 Frutos secos", "🫘 Leguminosas", "🌶️ Picante", "🧅 Cebolla/Ajo",
]
COND_OPTS = [
    "🩸 Diabetes", "💓 Hipertensión", "🎗️ Cáncer", "🛡️ Inmunocomprometido",
    "🫘 Enf. renal", "🌾 Celiaquía", "🤰 Embarazo", "🤱 Lactancia",
    "💉 Colesterol alto", "😣 Gastritis/GERD",
]
COND_RULES = {
    "🩸 Diabetes": "sin azucar, carbos bajo IG, max 45g carbos por comida",
    "💓 Hipertensión": "max 1500mg sodio al dia, incluir sodio en cada platillo",
    "🎗️ Cáncer": "antioxidantes, sin embutidos ni procesados",
    "🛡️ Inmunocomprometido": "todo cocido mas de 74 grados, cero alimentos crudos",
    "🌾 Celiaquía": "sin gluten, sin trigo cebada ni centeno",
    "🫘 Enf. renal": "bajo fosforo y potasio controlado",
    "🤰 Embarazo": "alto folato hierro DHA, sin mariscos crudos",
    "😣 Gastritis/GERD": "sin picante, sin citricos, sin fritos",
}
COND_MSG = {
    "🩸 Diabetes": "Sin azúcares simples, carbos de bajo IG, máx 45g por comida.",
    "💓 Hipertensión": "Máx 1500mg Na/día, sin sal añadida, rico en potasio.",
    "🎗️ Cáncer": "Antioxidantes, proteína de calidad, sin procesados.",
    "🛡️ Inmunocomprometido": "TODO cocido >74°C, sin nada crudo ni fermentado.",
    "🫘 Enf. renal": "Control de fósforo, potasio y proteína.",
    "🌾 Celiaquía": "Estrictamente sin gluten.",
    "🤰 Embarazo": "Mayor folato, hierro, DHA. Sin mariscos crudos.",
    "🤱 Lactancia": "Calorías extra, calcio suficiente.",
    "💉 Colesterol alto": "Menos grasas saturadas, más fibra y omega-3.",
    "😣 Gastritis/GERD": "Sin picante, cítricos ni fritos. Comidas pequeñas.",
}
DAYS = ["Lunes","Martes","Miércoles","Jueves","Viernes","Sábado","Domingo"]
MEAL_BG = {
    "Desayuno":"#e8f5e9","Comida":"#e3f2fd","Almuerzo":"#e3f2fd","Cena":"#f3e5f5",
    "Colación 1":"#fff8e1","Colación 2":"#fce4ec",
    "Pre-entreno":"#fce4ec","Post-entreno":"#e0f2f1",
}
MEAL_IC = {
    "Desayuno":"🌅","Comida":"☀️","Almuerzo":"☀️","Cena":"🌙",
    "Colación 1":"🍎","Colación 2":"🥝","Pre-entreno":"⚡","Post-entreno":"💪",
}

# ── Helpers ───────────────────────────────────────────────────────────────────
def get_bmr(w, h, a, sex):
    if sex == "♂️ Masculino":
        return 10*w + 6.25*h - 5*a + 5
    return 10*w + 6.25*h - 5*a - 161

def get_tdee(bmr, act_label, goals):
    factor = ACT_FACTORS.get(act_label, 1.55)
    t = bmr * factor
    if "⬇️ Bajar de peso" in goals:    t -= 400
    if "💪 Ganar masa muscular" in goals: t += 300
    return round(t)

def get_bmi(w, h):
    return round(w / ((h/100)**2), 1)

def bmi_info(b):
    if b < 18.5: return ("Bajo peso", "#e3f2fd", "#0d47a1")
    if b < 25:   return ("Normal",    "#e8f5e9", "#1b5e20")
    if b < 30:   return ("Sobrepeso", "#fff3e0", "#e65100")
    return ("Obesidad", "#fdecea", "#7f1d1d")

def tbar_html(items):
    cells = "".join(
        f'<div class="tbar-item"><div class="tbar-val">{it["v"]}</div>'
        f'<div class="tbar-lbl">{it["l"]}</div></div>'
        for it in items
    )
    return f'<div class="tbar">{cells}</div>'

def macros_html(t):
    pills = ""
    if t.get("calorias")  is not None: pills += f'<span class="pill pill-cal">🔥 {t["calorias"]} kcal</span>'
    if t.get("proteina")  is not None: pills += f'<span class="pill pill-pro">💪 P:{t["proteina"]}g</span>'
    if t.get("carbs")     is not None: pills += f'<span class="pill pill-carb">🍞 C:{t["carbs"]}g</span>'
    if t.get("grasas")    is not None: pills += f'<span class="pill pill-fat">🫒 G:{t["grasas"]}g</span>'
    if t.get("fibra")     is not None: pills += f'<span class="pill pill-fib">🌾 F:{t["fibra"]}g</span>'
    if t.get("sodio")     is not None: pills += f'<span class="pill pill-na">🧂 {t["sodio"]}mg</span>'
    return pills

# ── Prompt ────────────────────────────────────────────────────────────────────
def build_prompt(p, week_num, day_idx, used):
    meal_list = ["Desayuno", "Comida", "Cena"]
    if p["snacks"] >= 1: meal_list.append("Colación 1")
    if p["snacks"] >= 2: meal_list.append("Colación 2")
    if p["workout"]:
        meal_list += ["Pre-entreno", "Post-entreno"]

    rules = "; ".join(
        COND_RULES[c] for c in p["conditions"] if c in COND_RULES
    )
    avoid   = "Evitar: " + ",".join(p["restrictions"]) + "." if p["restrictions"] else ""
    no_rep  = "No repetir: " + ",".join(used[-12:]) + "."   if used             else ""
    day_name = DAYS[day_idx]

    schema = (
        '{"dia":' + str(day_idx+1) + ',"nombre_dia":"' + day_name + '",'
        '"comidas":[{"tipo":"Desayuno","nombre":"","porcion_g":0,'
        '"ingredientes":[{"nombre":"","cantidad":0,"unidad":"g",'
        '"calorias":0,"proteina":0,"carbs":0,"grasas":0}],'
        '"metodo_coccion":"","preparacion":["paso1","paso2"],'
        '"totales":{"calorias":0,"proteina":0,"carbs":0,"grasas":0,"fibra":0,"sodio":0}}],'
        '"totales_dia":{"calorias":0,"proteina":0,"carbs":0,"grasas":0,"fibra":0}}'
    )

    lines = [
        f"Eres nutriologo. Genera el menu del {day_name} (semana {week_num}) para:",
        f"{p['sex']}, {p['age']}a, {p['weight']}kg, {p['height']}cm, "
        f"{p['activity']}, {p['calories']}kcal/dia, dieta:{p['diet']}.",
        avoid,
        f"Reglas medicas: {rules}." if rules else "",
        no_rep,
        f"Comidas del dia: {', '.join(meal_list)}.",
        "",
        "Por cada comida incluye: nombre creativo, porcion_g, ingredientes con "
        "cantidad exacta (si usa aceite especifica tipo -oliva/coco/aguacate- y ml), "
        "metodo_coccion, 2 pasos de preparacion, macros por ingrediente "
        "(calorias/proteina/carbs/grasas) y totales del platillo "
        "(calorias/proteina/carbs/grasas/fibra/sodio). Suma los totales en totales_dia.",
        "",
        "Responde UNICAMENTE con JSON valido, sin texto adicional, "
        "sin bloques markdown, usando exactamente este esquema:",
        schema,
    ]
    return "\n".join(lines)

# ── Llamada API ───────────────────────────────────────────────────────────────
def api_call(client, prompt):
    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = "".join(b.text for b in msg.content if hasattr(b, "text")).strip()
    s, e = raw.index("{"), raw.rindex("}")
    return json.loads(raw[s:e+1])

# ── Session state ─────────────────────────────────────────────────────────────
def init_state():
    defaults = {
        "step": 0,
        "semanas": [],
        "cur_week": 0,
        "cur_day": 0,
        "generating": False,
        "error": "",
        "profile": {},
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ── HEADER ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hdr">
  <span style="font-size:2rem">🥗</span>
  <div>
    <h1>NutriPlan Pro</h1>
    <p>Planes alimenticios personalizados con IA</p>
  </div>
</div>
""", unsafe_allow_html=True)

# ── API KEY (sidebar) ─────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Configuración")
    api_key = st.text_input(
        "API Key de Anthropic",
        type="password",
        help="Obtén tu key en console.anthropic.com",
        placeholder="sk-ant-...",
    )
    st.markdown("""
    <small>1. Ve a <a href="https://console.anthropic.com" target="_blank">console.anthropic.com</a><br>
    2. Crea una API key<br>
    3. Pégala aquí</small>
    """, unsafe_allow_html=True)
    st.divider()
    if st.session_state.semanas:
        st.success(f"✅ Plan generado: {len(st.session_state.semanas)} semanas")
    if st.button("🔄 Nueva consulta", use_container_width=True):
        for k in ["semanas","step","cur_week","cur_day","error","profile"]:
            st.session_state[k] = [] if k in ("semanas",) else 0 if k in ("cur_week","cur_day","step") else "" if k == "error" else {}
        st.rerun()

# ── STEP INDICATOR ────────────────────────────────────────────────────────────
STEP_LABELS = ["👤 Perfil","🎯 Objetivos","🥗 Dieta","⚠️ Condiciones","📋 Plan"]
cols = st.columns(5)
for i, lbl in enumerate(STEP_LABELS):
    with cols[i]:
        if i == st.session_state.step:
            st.markdown(f"<div style='text-align:center;background:#5C7A5C;color:#fff;border-radius:9px;padding:6px 4px;font-size:.7rem;font-weight:700'>{lbl}</div>", unsafe_allow_html=True)
        elif i < st.session_state.step:
            st.markdown(f"<div style='text-align:center;background:#A8C5A0;color:#2C3E2D;border-radius:9px;padding:6px 4px;font-size:.7rem;font-weight:700'>✓ {lbl}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div style='text-align:center;background:#FAFAF5;color:#7A7A6A;border-radius:9px;padding:6px 4px;font-size:.7rem;font-weight:700;border:1.5px solid #E8DDD0'>{lbl}</div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# PASO 0: PERFIL
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.step == 0:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("### 👤 Datos del paciente")

    name = st.text_input("Nombre del paciente", placeholder="Nombre completo")

    c1, c2, c3 = st.columns(3)
    with c1: age    = st.number_input("Edad (años)", 5, 100, 30)
    with c2: weight = st.number_input("Peso (kg)",  20.0, 300.0, 65.0, 0.5)
    with c3: height = st.number_input("Talla (cm)", 100, 220, 165)

    sex      = st.radio("Sexo biológico", ["♀️ Femenino","♂️ Masculino"], horizontal=True)
    activity = st.selectbox("Nivel de actividad física", list(ACT_FACTORS.keys()), index=2)
    weeks    = st.select_slider("Duración del plan", ["2","3","4"], value="3")

    if weight and height and age:
        bv = get_bmi(weight, height)
        bl, bbg, bc = bmi_info(bv)
        cal = get_tdee(get_bmr(weight, height, age, sex), activity, [])
        st.markdown(
            f'<div class="alrt-info">📊 IMC: <b>{bv}</b> — '
            f'<span class="pill" style="background:{bbg};color:{bc}">{bl}</span></div>',
            unsafe_allow_html=True
        )
        st.markdown(
            f'<div class="alrt-ok">🔥 Estimado calórico base: <b>{cal} kcal/día</b></div>',
            unsafe_allow_html=True
        )

    st.markdown('</div>', unsafe_allow_html=True)

    if st.button("Continuar →", type="primary", use_container_width=True):
        if not name.strip():
            st.error("Ingresa el nombre del paciente.")
        else:
            st.session_state.profile.update({
                "name": name, "age": age, "weight": weight,
                "height": height, "sex": sex, "activity": activity, "weeks": weeks,
            })
            st.session_state.step = 1
            st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# PASO 1: OBJETIVOS
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.step == 1:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("### 🎯 Objetivos y colaciones")

    goals   = st.multiselect("Meta principal (puedes elegir varios)", GOAL_OPTS)
    workout = st.radio("¿El paciente entrena?", ["❌ No por ahora","✅ Sí — incluir Pre y Post-entreno"], horizontal=True)
    snacks  = st.slider("Colaciones intermedias por día", 0, 3, 1,
                        help="0=sin | 1=tarde | 2=mañana+tarde | 3=+noche")
    st.markdown('</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1,3])
    with col1:
        if st.button("← Atrás", use_container_width=True):
            st.session_state.step = 0; st.rerun()
    with col2:
        if st.button("Continuar →", type="primary", use_container_width=True):
            if not goals:
                st.error("Selecciona al menos un objetivo.")
            else:
                st.session_state.profile.update({
                    "goals": goals,
                    "workout": "✅" in workout,
                    "snacks": snacks,
                })
                st.session_state.step = 2; st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# PASO 2: DIETA
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.step == 2:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("### 🥗 Tipo de dieta")

    p = st.session_state.profile
    goals    = p.get("goals", [])
    weight   = p.get("weight", 65)
    height   = p.get("height", 165)
    conds    = p.get("conditions", [])

    # Sugerencias
    suggs = []
    bv = get_bmi(weight, height) if weight and height else 0
    if "🩸 Diabetes"      in conds:                             suggs.append(("Low-Carb",       "low_carb",      "🥗 Low-Carb"))
    if "💓 Hipertensión"  in conds:                             suggs.append(("DASH",            "dash",          "❤️ DASH"))
    if "💪 Ganar masa muscular" in goals:                       suggs.append(("Hiperproteica",   "hiper_proteica","💪 Hiperproteica"))
    if bv > 27 and "⬇️ Bajar de peso" in goals:                suggs.append(("Hipocalórica",    "hipocalorica",  "🔥 Hipocalórica"))
    if any(c in conds for c in ["🎗️ Cáncer","🛡️ Inmunocomprometido"]):
                                                                suggs.append(("Mediterránea",    "mediterranea",  "🫒 Mediterránea"))
    if suggs:
        st.markdown('<div class="section-title">💡 Sugerencias según el perfil:</div>', unsafe_allow_html=True)
        sc = st.columns(len(suggs))
        for i,(n,_,lbl) in enumerate(suggs):
            sc[i].info(f"**{lbl}**\n\nRecomendada para tu perfil")

    diet = st.selectbox("Tipo de dieta", DIET_OPTS, index=0)
    st.divider()
    restrictions = st.multiselect("🚫 Alimentos a evitar / alergias", RESTR_OPTS)
    st.markdown('</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1,3])
    with col1:
        if st.button("← Atrás", use_container_width=True):
            st.session_state.step = 1; st.rerun()
    with col2:
        if st.button("Continuar →", type="primary", use_container_width=True):
            st.session_state.profile.update({
                "diet": DIET_IDS.get(diet, "balanceada"),
                "diet_label": diet,
                "restrictions": [r.split(" ",1)[1] for r in restrictions],
            })
            st.session_state.step = 3; st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# PASO 3: CONDICIONES
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.step == 3:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("### ⚠️ Condiciones especiales de salud")

    conditions = st.multiselect(
        "Condiciones médicas del paciente (deja vacío si ninguna)",
        COND_OPTS,
    )
    for c in conditions:
        if c in COND_MSG:
            danger = c in ["🎗️ Cáncer","🛡️ Inmunocomprometido","🩸 Diabetes"]
            cls = "alrt-danger" if danger else "alrt-warn"
            st.markdown(
                f'<div class="{cls}"><b>{c}:</b> {COND_MSG[c]}</div>',
                unsafe_allow_html=True
            )

    st.divider()
    p = st.session_state.profile
    goals_str = ", ".join(p.get("goals",[])) or "—"
    cal = get_tdee(
        get_bmr(p.get("weight",65), p.get("height",165), p.get("age",30), p.get("sex","♀️ Femenino")),
        p.get("activity","🏊 Moderado (3-5 días/sem)"),
        p.get("goals",[])
    )
    st.markdown(f"""
    <div style="background:#F5F0E8;border-radius:11px;padding:13px">
    <b>📋 Resumen del plan</b><br><br>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:7px;font-size:.85rem">
      <div>👤 <b>{p.get('name','—')}</b></div><div>🔥 <b>{cal} kcal/día</b></div>
      <div>🎯 {goals_str}</div><div>🥗 {p.get('diet_label','—')}</div>
      <div>📅 {p.get('weeks','3')} semanas</div><div>⚡ Entreno: {'✅' if p.get('workout') else '❌'} | Col: {p.get('snacks',1)}</div>
    </div></div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1,3])
    with col1:
        if st.button("← Atrás", use_container_width=True):
            st.session_state.step = 2; st.rerun()
    with col2:
        if st.button("🚀 Generar Plan Completo", type="primary", use_container_width=True):
            if not api_key:
                st.error("Ingresa tu API Key de Anthropic en el panel izquierdo.")
            else:
                st.session_state.profile.update({
                    "conditions": conditions,
                    "calories": cal,
                })
                st.session_state.step = 4
                st.session_state.semanas = []
                st.session_state.cur_week = 0
                st.session_state.cur_day  = 0
                st.session_state.error    = ""
                st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# PASO 4: GENERACIÓN Y VISUALIZACIÓN DEL PLAN
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.step == 4:
    p       = st.session_state.profile
    total_w = int(p.get("weeks","3"))
    total_d = total_w * 7

    # ── Generar si no hay datos ───────────────────────────────────────────────
    if not st.session_state.semanas and not st.session_state.error:
        try:
            client = anthropic.Anthropic(api_key=api_key)
        except Exception as e:
            st.error(f"API Key inválida: {e}")
            st.stop()

        progress_bar = st.progress(0, text="Iniciando generación...")
        used = []
        semanas = []

        try:
            for w in range(1, total_w+1):
                dias = []
                for d in range(7):
                    done = (w-1)*7 + d
                    pct  = done / total_d
                    progress_bar.progress(pct, text=f"Semana {w}/{total_w} · {DAYS[d]}...")
                    day_data = api_call(client, build_prompt(p, w, d, used))
                    for m in day_data.get("comidas", []):
                        if m.get("nombre"): used.append(m["nombre"])
                    dias.append(day_data)
                semanas.append({"numero": w, "dias": dias})

            progress_bar.progress(1.0, text="✅ Plan generado completo")
            st.session_state.semanas = semanas
            st.rerun()

        except Exception as e:
            progress_bar.empty()
            st.session_state.error = str(e)
            st.rerun()

    # ── Error ─────────────────────────────────────────────────────────────────
    if st.session_state.error and not st.session_state.semanas:
        st.markdown(
            f'<div class="alrt-danger">❌ <b>Error:</b> {st.session_state.error}</div>',
            unsafe_allow_html=True
        )
        col1, col2 = st.columns(2)
        with col1:
            if st.button("← Volver a configurar"):
                st.session_state.step = 3; st.rerun()
        with col2:
            if st.button("🔄 Reintentar", type="primary"):
                st.session_state.error = ""; st.rerun()
        st.stop()

    # ── Mostrar plan ──────────────────────────────────────────────────────────
    if not st.session_state.semanas:
        st.stop()

    semanas = st.session_state.semanas
    pmult   = 2.0 if "💪 Ganar masa muscular" in p.get("goals",[]) else 1.6
    cal     = p.get("calories", 2000)
    weight  = p.get("weight", 65)

    # Barra de objetivos
    st.markdown(tbar_html([
        {"v": cal,                             "l": "Kcal/día"},
        {"v": f"{round(pmult*weight)}g",       "l": "Proteína obj."},
        {"v": f"{len(semanas)}/{total_w}",     "l": "Semanas listas"},
    ]), unsafe_allow_html=True)

    # Tabs principales
    tab_plan, tab_res = st.tabs(["📋 Plan semanal", "📊 Resumen nutricional"])

    # ── TAB PLAN ─────────────────────────────────────────────────────────────
    with tab_plan:
        # Selector de semana
        sem_names = [f"Semana {w['numero']}" for w in semanas]
        cur_w_name = st.select_slider("", sem_names, value=sem_names[st.session_state.cur_week])
        st.session_state.cur_week = sem_names.index(cur_w_name)
        wk   = semanas[st.session_state.cur_week]
        dias = wk["dias"]

        # Tabs días
        day_names = [d.get("nombre_dia", f"Día {i+1}") for i,d in enumerate(dias)]
        day_tabs  = st.tabs(day_names)

        for di, (day_tab, day) in enumerate(zip(day_tabs, dias)):
            with day_tab:
                dt = day.get("totales_dia", {})

                # Totales del día
                day_items = [
                    {"v": dt.get("calorias","—"),                             "l":"Kcal"},
                    {"v": f'{dt["proteina"]}g' if "proteina" in dt else "—", "l":"Proteína"},
                    {"v": f'{dt["carbs"]}g'    if "carbs"    in dt else "—", "l":"Carbos"},
                    {"v": f'{dt["grasas"]}g'   if "grasas"   in dt else "—", "l":"Grasas"},
                ]
                if "fibra" in dt:
                    day_items.append({"v": f'{dt["fibra"]}g', "l":"Fibra"})
                st.markdown(tbar_html(day_items), unsafe_allow_html=True)

                # Comidas
                for mi, meal in enumerate(day.get("comidas", [])):
                    t   = meal.get("totales", {})
                    bg  = MEAL_BG.get(meal.get("tipo",""), "#f5f5f5")
                    ic  = MEAL_IC.get(meal.get("tipo",""), "🍽️")
                    key = f"meal_{st.session_state.cur_week}_{di}_{mi}"

                    with st.expander(
                        f"{ic} **{meal.get('nombre','—')}** — {meal.get('tipo','')} "
                        + (f"({meal.get('porcion_g','')}g)" if meal.get("porcion_g") else ""),
                        expanded=False
                    ):
                        # Macros del platillo
                        st.markdown(
                            f'<div style="background:{bg};padding:7px 10px;border-radius:8px;margin-bottom:8px">'
                            + macros_html(t) + "</div>",
                            unsafe_allow_html=True
                        )

                        # Método
                        if meal.get("metodo_coccion"):
                            st.markdown(
                                f'<div class="alrt-info">🍳 <b>Método:</b> {meal["metodo_coccion"]}</div>',
                                unsafe_allow_html=True
                            )

                        # Ingredientes
                        ings = meal.get("ingredientes", [])
                        if ings:
                            st.markdown('<div class="recipe-box"><h5>📦 Ingredientes</h5>', unsafe_allow_html=True)
                            rows = []
                            for g in ings:
                                rows.append({
                                    "Ingrediente": g.get("nombre",""),
                                    "Cantidad":    f'{g.get("cantidad","")} {g.get("unidad","g")}',
                                    "Kcal":        g.get("calorias",0),
                                    "Proteína(g)": g.get("proteina",0),
                                    "Carbos(g)":   g.get("carbs",0),
                                    "Grasas(g)":   g.get("grasas",0),
                                })
                            st.dataframe(rows, use_container_width=True, hide_index=True)
                            st.markdown('</div>', unsafe_allow_html=True)

                        # Preparación
                        prep = meal.get("preparacion", [])
                        if prep:
                            st.markdown('<div class="recipe-box"><h5>👨‍🍳 Preparación</h5>', unsafe_allow_html=True)
                            for i, paso in enumerate(prep, 1):
                                st.markdown(f"**{i}.** {paso}")
                            st.markdown('</div>', unsafe_allow_html=True)

    # ── TAB RESUMEN ───────────────────────────────────────────────────────────
    with tab_res:
        st.markdown(f"""
        <div class="card">
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:.87rem;margin-bottom:12px">
          <div>👤 <b>{p.get('name','—')}</b></div>
          <div>📅 {p.get('weeks','3')} semanas</div>
          <div>🥗 {p.get('diet_label','—')}</div>
          <div>🎯 {', '.join(p.get('goals',[])) or '—'}</div>
          <div>🔥 {cal} kcal/día</div>
          <div>⚠️ {', '.join(p.get('conditions',[])) or 'Ninguna'}</div>
        </div></div>
        """, unsafe_allow_html=True)

        st.markdown(tbar_html([
            {"v": cal,                                                      "l":"Kcal/día"},
            {"v": f"{round(pmult*weight)}g",                               "l":"Proteína"},
            {"v": f"{round(cal*.3/9)}g",                                   "l":"Grasas"},
            {"v": f"{round((cal - pmult*weight*4 - cal*.3)/4)}g",         "l":"Carbos"},
        ]), unsafe_allow_html=True)

    # Botones finales
    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        if st.button("← Nueva consulta", use_container_width=True):
            for k in ["semanas","step","cur_week","cur_day","error","profile"]:
                st.session_state[k] = [] if k=="semanas" else 0 if k in ("cur_week","cur_day","step") else "" if k=="error" else {}
            st.rerun()
    with col2:
        if st.button("🔄 Regenerar plan", type="primary", use_container_width=True):
            st.session_state.semanas = []
            st.session_state.error   = ""
            st.rerun()
