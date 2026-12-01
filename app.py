import streamlit as st
import navegacion
import razonamiento
import motor_reglas
import aplicaciones_ia

# 1. Configuración de la página
st.title("🛡️ Sistema Multi-Agente para la Gestión Autónoma de Emergencias y Rescate")
st.subheader("Simulación Interactiva de Exploración, Evaluación de Riesgos y Toma de Decisiones")
st.write("Entorno autónomo con arquitectura Percepción-Estado-Acción, Razonamiento Probabilístico y Representación del Conocimiento.")


# 2. Cargar CSS
with open("styles.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# 3. Definición del entorno
mapa_edificio = [[0, 1, 0, 0, 2], [0, 1, 0, 0, 0], [0, 0, 0, 1, 0], [1, 0, 0, 0, 0], [0, 0, 1, 0, 0]]

# 4. Función para dibujar el tablero
def dibujar_tablero(mapa, r_alfa, r_beta):
    st.write("") 
    for fila_idx, fila in enumerate(mapa):
        cols = st.columns(5)
        for col_idx, casilla in enumerate(fila):
            if (fila_idx, col_idx) == r_alfa:
                contenido = "🤖 <span style='color:#ff5555;'>R-Alfa</span>"
            elif (fila_idx, col_idx) == r_beta:
                contenido = "🤖 <span style='color:#55ff55;'>R-Beta</span>"
            elif casilla == 1:
                contenido = "🧱 Muro"
            elif (fila_idx, col_idx) == st.session_state.pos_victima:
                contenido = "🚨 Víctima"
            else:
                contenido = "<span style='color:#8b949e;'>🌌 Vacío</span>"
            
            html_casilla = f"<div class='casilla-moderna'>{contenido}</div>"
            cols[col_idx].markdown(html_casilla, unsafe_allow_html=True)

# 5. Inicializar memoria dinámica
if "pos_alfa" not in st.session_state:
    st.session_state.pos_alfa = (0, 0)
if "pos_beta" not in st.session_state:
    st.session_state.pos_beta = (4, 4)
if "pos_victima" not in st.session_state:
    st.session_state.pos_victima = (0, 4)
if "bateria_alfa" not in st.session_state:
    st.session_state.bateria_alfa = 100.0

# 6. Renderizar tablero
st.write("---")
dibujar_tablero(mapa_edificio, st.session_state.pos_alfa, st.session_state.pos_beta)
st.write("---")

# 7. Panel de Control de Movimiento
st.subheader("🕹️ Panel de Control del Operador")
pos_victima = st.session_state.pos_victima

if st.session_state.pos_alfa == pos_victima or st.session_state.pos_beta == pos_victima:
    if st.button("🔄 Reiniciar Simulación"):
        st.session_state.pos_alfa = (0, 0)
        st.session_state.pos_beta = (4, 4)
        st.session_state.pos_victima = (0, 4)
        st.rerun()
else:
    if st.button("Dar siguiente paso de rescate (Ambos Robots)"):
        ruta_alfa = navegacion.algoritmo_a_estrella(mapa_edificio, st.session_state.pos_alfa, pos_victima)
        idx_alfa = ruta_alfa.index(st.session_state.pos_alfa)
        if idx_alfa < len(ruta_alfa) - 1:
            st.session_state.pos_alfa = ruta_alfa[idx_alfa + 1]
            
        ruta_beta = navegacion.algoritmo_a_estrella(mapa_edificio, st.session_state.pos_beta, pos_victima)
        idx_beta = ruta_beta.index(st.session_state.pos_beta)
        if idx_beta < len(ruta_beta) - 1:
            st.session_state.pos_beta = ruta_beta[idx_beta + 1]
            
        st.rerun()

# 8. MÓDULO COGNITIVO: Sensores, Teorema de Bayes y Red Semántica
st.write("---")
st.subheader("🧠 Módulo Cognitivo: Razonamiento Probabilístico y Conocimiento")


col_sensores, col_bayes = st.columns(2)

with col_sensores:
    st.markdown("**Lectura de Sensores en Zona de Víctima**")
    ruido_detectado = st.checkbox("Sensor Acústico: ¿Se detectan golpes o voces?", value=True)
    temperatura = st.slider("Sensor Térmico: Temperatura ambiental (°C)", min_value=15, max_value=80, value=28)
    nivel_humo = st.selectbox("Sensor Óptico/Químico: Nivel de Humo", ["Bajo", "Medio", "Alto"])

prob_solo_ruido, prob_final = razonamiento.calcular_probabilidad_sobreviviente(temperatura, ruido_detectado)

with col_bayes:
    st.markdown("**Inferencia Bayesiana (Lógica No-Monótona)**")
    st.metric(
        label="1. Creencia tras Evidencia Acústica P(Viva | Ruido)", 
        value=f"{prob_solo_ruido}%"
    )
    delta_no_monotono = round(prob_final - prob_solo_ruido, 1)
    st.metric(
        label="2. Creencia Final con Temperatura P(Viva | Ruido, Temp)", 
        value=f"{prob_final}%",
        delta=f"{delta_no_monotono}% por cambio térmico"
    )

# Visualización de la Red Semántica (U2.3, U2.4)
st.markdown("**Red Semántica del Dominio de Emergencia**")
relaciones = razonamiento.generar_red_semantica(temperatura, nivel_humo, ruido_detectado)

# Construimos el grafo en formato DOT para renderizarlo visualmente en Streamlit
grafo_dot = 'digraph RedSemantica {\n  rankdir=LR;\n  node [shape=box, style="rounded,filled", fillcolor="#1f2937", fontcolor="white", color="#3b82f6"];\n  edge [color="#9ca3af", fontcolor="#d1d5db", fontsize=10];\n'
for rel in relaciones:
    grafo_dot += f'  "{rel["origen"]}" -> "{rel["destino"]}" [label=" {rel["relacion"]} "];\n'
grafo_dot += '}'

st.graphviz_chart(grafo_dot)

# 9. Barra Lateral (Sidebar)
st.sidebar.header("📊 Estado del Sistema")
st.sidebar.write(f"**Posición Robot Alfa:** {st.session_state.pos_alfa}")
st.sidebar.write(f"**Posición Robot Beta:** {st.session_state.pos_beta}")

dist_alfa = navegacion.calcular_distancia_manhattan(st.session_state.pos_alfa, pos_victima)
dist_beta = navegacion.calcular_distancia_manhattan(st.session_state.pos_beta, pos_victima)

st.sidebar.write(f"**Distancia Alfa a Víctima:** {dist_alfa} casillas")
st.sidebar.write(f"**Distancia Beta a Víctima:** {dist_beta} casillas")
st.sidebar.write("---")
st.sidebar.write(f"**Probabilidad de Supervivencia:** {prob_final}%")

if st.session_state.pos_alfa == pos_victima or st.session_state.pos_beta == pos_victima:
    st.sidebar.write("---")
    st.sidebar.markdown("<h3 style='color: #ff5555; text-align: center;'>🚨 VÍCTIMA LOCALIZADA - MISIÓN DE RESCATE EXITOSA</h3>", unsafe_allow_html=True)

# 10. MÓDULO DE REGLAS Y BÚSQUEDA SISTEMÁTICA (UNIDAD 3)
st.write("---")
st.subheader("⚙️ Unidad 3: Motor de Inferencia y Análisis de Búsqueda")

col_reglas, col_busqueda = st.columns(2)

with col_reglas:
    st.markdown("**Sistema Basado en Reglas (Forward Chaining)**")
    hechos_finales, reglas_activadas = motor_reglas.ejecutar_motor_inferencia(
        temperatura, nivel_humo, ruido_detectado, prob_final
    )
    st.info(f"**Decisión Táctica:** {hechos_finales['accion_robot']}")
    st.warning(f"**Triaje Médico (SE):** {hechos_finales['prioridad_triaje']}")
    
    st.markdown("**Traza de Reglas Disparadas:**")
    for regla in reglas_activadas:
        st.code(regla, language="text")

with col_busqueda:
    st.markdown("**Búsqueda Sistemática (BFS) vs. Heurística (A*)**")
    ruta_bfs, nodos_bfs = navegacion.algoritmo_bfs(mapa_edificio, st.session_state.pos_alfa, pos_victima)
    ruta_a, nodos_a = navegacion.algoritmo_a_estrella_metricas(mapa_edificio, st.session_state.pos_alfa, pos_victima)
    
    st.metric(
        label="Nodos Explorados con BFS (Búsqueda Ciega)", 
        value=f"{nodos_bfs} nodos"
    )
    st.metric(
        label="Nodos Explorados con A* (Heurística Manhattan)", 
        value=f"{nodos_a} nodos",
        delta=f"{nodos_a - nodos_bfs} nodos vs BFS",
        delta_color="inverse"
    )
    st.caption(f"Longitud de ruta óptima hallada: {len(ruta_a) - 1} pasos desde la posición actual de R-Alfa.")

# 11. MÓDULO DE APLICACIONES CON TÉCNICAS DE IA (UNIDAD 4)
st.write("---")
st.subheader("🚀 Unidad 4: Aplicaciones Avanzadas de Inteligencia Artificial")

tab_pln, tab_difusa, tab_rna, tab_vision, tab_robotica = st.tabs([
    "💬 4.5 PLN (Comandos)", 
    "🎛️ 4.4 Lógica Difusa", 
    "🧠 4.2 Red Neuronal", 
    "👁️ 4.3 Visión Artificial",
    "🦾 4.1 Robótica"
])

with tab_pln:
    st.markdown("**Procesamiento de Lenguaje Natural (Extracción de Intenciones y Entidades)**")
    comando = st.text_input("Escribe una orden al robot:", value="R-Alfa ve a la fila 3 columna 4")
    if st.button("Ejecutar Orden PLN"):
        resultado_pln = aplicaciones_ia.procesar_comando_pln(comando)
        st.json(resultado_pln)
        if resultado_pln["intencion"] == "MOVER_A_COORDENADA" and resultado_pln["coordenadas"]:
            f, c = resultado_pln["coordenadas"]
            if mapa_edificio[f][c] != 1:
                st.session_state.pos_victima = (f, c)
                st.success(f"Objetivo actualizado a {resultado_pln['coordenadas']} para {resultado_pln['robot']}.")
                st.rerun()
            else:
                st.error("La coordenada indicada corresponde a un muro (obstáculo).")

with tab_difusa:
    st.markdown("**Controlador Difuso Mamdani (Regulación de Velocidad)**")
    dist_obs = st.slider("Proximidad a obstáculo (cm)", min_value=10, max_value=200, value=95)
    vel_difusa, membresias = aplicaciones_ia.controlador_difuso_velocidad(dist_obs, temperatura)
    c1, c2 = st.columns(2)
    c1.metric("Velocidad Recomendada por Actuadores", f"{vel_difusa} %")
    c2.write("**Grados de Membresía (Distancia):**")
    c2.json(membresias)

with tab_rna:
    st.markdown("**Perceptrón Multicapa (MLP) - Clasificación de Daño Estructural**")
    col_v, col_g = st.columns(2)
    vibracion = col_v.slider("Sensor Sísmico: Vibración (Hz)", 0, 100, 35)
    grieta = col_g.slider("Sensor Láser: Ancho de Grieta (mm)", 0, 50, 12)
    diagnostico_rna, probs_rna = aplicaciones_ia.evaluar_dano_estructural_rna(vibracion, grieta, temperatura)
    st.info(f"**Clasificación de la Red Neuronal:** {diagnostico_rna}")
    st.bar_chart(probs_rna)

with tab_vision:
    st.markdown("**Visión Artificial con OpenCV (Segmentación HSV y Detección de Contornos)**")
    senal_pared = st.selectbox(
        "Simular lectura de cámara frontal del robot:",
        ["Señal Roja (Fuego / Peligro)", "Señal Verde (Ruta de Evacuación)", "Señal Azul (Zona de Víctima / Auxilio)", "Pared Vacía"]
    )
    imagen_procesada, texto_deteccion = aplicaciones_ia.procesar_camara_opencv(senal_pared)
    col_img, col_det = st.columns([1, 1])
    col_img.image(imagen_procesada, caption="Feed Cámara Robot (Bounding Box OpenCV)")
    col_det.success(texto_deteccion)

with tab_robotica:
    st.markdown("**Modelo Cinemático Diferencial y Telemetría de Actuadores**")
    telemetria = aplicaciones_ia.calcular_cinematica_actuadores((0, 0), st.session_state.pos_alfa, st.session_state.bateria_alfa)
    m1, m2, m3 = st.columns(3)
    m1.metric("Orientación R-Alfa", telemetria["orientacion"])
    m2.metric("Batería Restante", f"{telemetria['bateria']}%")
    m3.write(f"**Estado de Motores:**\n{telemetria['estado_motores']}")
