import numpy as np
import cv2
import re

# =====================================================================
# U4.1: ROBÓTICA (Cinemática de Actuadores y Telemetría Energética)
# =====================================================================
def calcular_cinematica_actuadores(pos_anterior, pos_actual, bateria_actual):
    """
    Simula los actuadores diferenciales del robot en la cuadrícula:
    calcula orientación, giro necesario y consumo de batería.
    """
    df = pos_actual[0] - pos_anterior[0]
    dc = pos_actual[1] - pos_anterior[1]

    if df < 0:
        orientacion = "Norte (0°)"
        motores = "Izq: 100% | Der: 100% (Avance)"
    elif df > 0:
        orientacion = "Sur (180°)"
        motores = "Izq: 100% | Der: 100% (Avance)"
    elif dc > 0:
        orientacion = "Este (90°)"
        motores = "Izq: 100% | Der: 40% (Giro Der.)"
    elif dc < 0:
        orientacion = "Oeste (270°)"
        motores = "Izq: 40% | Der: 100% (Giro Izq.)"
    else:
        orientacion = "En Espera (0°)"
        motores = "Izq: 0% | Der: 0% (Freno Activo)"

    consumo = 2.5 if (df != 0 or dc != 0) else 0.2
    nueva_bateria = max(0.0, round(bateria_actual - consumo, 1))

    return {
        "orientacion": orientacion,
        "estado_motores": motores,
        "bateria": nueva_bateria
    }


# =====================================================================
# U4.2: REDES NEURONALES ARTIFICIALES (Perceptrón Multicapa - MLP)
# =====================================================================
def evaluar_dano_estructural_rna(vibracion_hz, ancho_grieta_mm, temperatura):
    """
    Red Neuronal Feed-Forward (3 entradas -> 4 neuronas ocultas -> 3 salidas)
    para clasificar el daño de la estructura: Leve, Moderado o Severo.
    """
    # Normalización de entradas (forma: 3,)
    x = np.array([
        min(vibracion_hz / 100.0, 1.0),
        min(ancho_grieta_mm / 50.0, 1.0),
        min(temperatura / 80.0, 1.0)
    ])

    # Pesos sinápticos W1 de forma (3, 4) -> 3 entradas x 4 neuronas ocultas
    W1 = np.array([
        [-1.5,  0.5,  2.2,  1.5],
        [-1.2,  0.8,  2.5, -0.4],
        [-1.0,  0.6,  1.8, -1.9]
    ])
    b1 = np.array([1.2, 0.2, -0.8, 0.1])

    # Activación ReLU en capa oculta (forma: 4,)
    capa_oculta = np.maximum(0, np.dot(x, W1) + b1)

    # Pesos sinápticos W2 de forma (4, 3) -> 4 neuronas ocultas x 3 clases
    W2 = np.array([
        [ 2.0, -0.5, -1.5],
        [-0.5,  1.8, -0.5],
        [-1.8, -0.4,  2.4],
        [ 1.2,  0.3, -1.2]
    ])
    b2 = np.array([0.5, 0.1, -0.6])

    # Capa de salida con Softmax (Probabilidades por clase)
    logits = np.dot(capa_oculta, W2) + b2
    exp_logits = np.exp(logits - np.max(logits))
    probabilidades = exp_logits / np.sum(exp_logits)

    clases = [
        "🟢 Daño Leve (Estructura Segura)",
        "🟡 Daño Moderado (Precaución)",
        "🔴 Daño Severo (Riesgo de Colapso)"
    ]
    indice_ganador = int(np.argmax(probabilidades))

    return clases[indice_ganador], {
        "Leve": round(float(probabilidades[0]) * 100, 1),
        "Moderado": round(float(probabilidades[1]) * 100, 1),
        "Severo": round(float(probabilidades[2]) * 100, 1)
    }


# =====================================================================
# U4.3: VISIÓN ARTIFICIAL (Detección de Señales con OpenCV)
# =====================================================================
def procesar_camara_opencv(escenario_simulado):
    """
    Genera la captura simulada de la cámara del robot y aplica segmentación
    en espacio de color HSV con OpenCV para detectar códigos de emergencia.
    """
    img = np.full((180, 320, 3), (60, 60, 65), dtype=np.uint8)
    ruido = np.random.randint(-10, 10, (180, 320, 3), dtype=np.int16)
    img = np.clip(img.astype(np.int16) + ruido, 0, 255).astype(np.uint8)

    if escenario_simulado == "Señal Roja (Fuego / Peligro)":
        cv2.rectangle(img, (110, 40), (210, 140), (30, 30, 220), -1)
        cv2.putText(img, "PELIGRO", (122, 95), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    elif escenario_simulado == "Señal Verde (Ruta de Evacuación)":
        cv2.circle(img, (160, 90), 50, (40, 200, 40), -1)
        cv2.putText(img, "SALIDA", (128, 95), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    elif escenario_simulado == "Señal Azul (Zona de Víctima / Auxilio)":
        pts = np.array([[160, 35], [105, 140], [215, 140]], np.int32)
        cv2.fillPoly(img, [pts], (220, 100, 20))
        cv2.putText(img, "SOS", (142, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    
    # Rangos HSV para Rojo, Verde y Azul
    mask_rojo = cv2.inRange(hsv, np.array([0, 120, 70]), np.array([10, 255, 255]))
    mask_verde = cv2.inRange(hsv, np.array([35, 100, 70]), np.array([85, 255, 255]))
    mask_azul = cv2.inRange(hsv, np.array([95, 120, 70]), np.array([130, 255, 255]))

    deteccion = "Sin señales detectadas en pared"
    mask_activa = np.zeros_like(mask_rojo)

    if cv2.countNonZero(mask_rojo) > 500:
        deteccion = "🚨 ALERTA VISUAL: Código ROJO (Fuego / Zona Restringida)"
        mask_activa = mask_rojo
    elif cv2.countNonZero(mask_verde) > 500:
        deteccion = "✅ GUÍA VISUAL: Código VERDE (Ruta Segura / Salida)"
        mask_activa = mask_verde
    elif cv2.countNonZero(mask_azul) > 500:
        deteccion = "🆘 BÚSQUEDA VISUAL: Código AZUL (Refugio / Víctima Cercana)"
        mask_activa = mask_azul

    contornos, _ = cv2.findContours(mask_activa, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for cnt in contornos:
        if cv2.contourArea(cnt) > 500:
            x, y, w, h = cv2.boundingRect(cnt)
            cv2.rectangle(img, (x - 5, y - 5), (x + w + 5, y + h + 5), (0, 255, 255), 2)

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    return img_rgb, deteccion


# =====================================================================
# U4.4: LÓGICA DIFUSA / FUZZY LOGIC (Controlador de Velocidad)
# =====================================================================
def controlador_difuso_velocidad(distancia_obstaculo_cm, temperatura):
    """
    Controlador difuso Mamdani con funciones de membresía triangulares/trapezoidales.
    Entradas: Distancia a obstáculo (0-200 cm) y Temperatura (15-80 °C).
    Salida: Velocidad recomendada del robot (0-100%).
    """
    mu_cerca = max(0.0, min(1.0, (80.0 - distancia_obstaculo_cm) / 60.0))
    mu_medio = max(0.0, min((distancia_obstaculo_cm - 40.0) / 50.0, (160.0 - distancia_obstaculo_cm) / 50.0))
    mu_lejos = max(0.0, min(1.0, (distancia_obstaculo_cm - 110.0) / 60.0))

    mu_seguro = max(0.0, min(1.0, (55.0 - temperatura) / 25.0))
    mu_peligro = max(0.0, min(1.0, (temperatura - 35.0) / 25.0))

    w_lenta = max(mu_cerca, mu_peligro)
    w_media = min(mu_medio, mu_seguro)
    w_rapida = min(mu_lejos, mu_seguro)

    suma_pesos = w_lenta + w_media + w_rapida
    if suma_pesos == 0:
        velocidad = 50.0
    else:
        velocidad = (w_lenta * 25.0 + w_media * 60.0 + w_rapida * 95.0) / suma_pesos

    membresias = {
        "Cerca": round(mu_cerca, 2),
        "Medio": round(mu_medio, 2),
        "Lejos": round(mu_lejos, 2)
    }
    return round(velocidad, 1), membresias


# =====================================================================
# U4.5: PROCESAMIENTO DE LENGUAJE NATURAL - PLN (Parser de Comandos)
# =====================================================================
def procesar_comando_pln(texto_usuario):
    """
    Extrae Intención y Entidades (Robot, Coordenadas) desde lenguaje natural.
    Ej: "Robot Alfa ve a la fila 2 columna 3"
    """
    texto = texto_usuario.lower().strip()
    
    if "beta" in texto:
        robot = "R-Beta"
    else:
        robot = "R-Alfa"

    if any(p in texto for p in ["ve", "mover", "ir", "dirigete", "desplaza", "rescata"]):
        intencion = "MOVER_A_COORDENADA"
    elif any(p in texto for p in ["escanea", "revisa", "analiza", "busca", "fuego"]):
        intencion = "ESCANEAR_ZONA"
    elif any(p in texto for p in ["detente", "alto", "para", "espera"]):
        intencion = "DETENER_AGENTE"
    else:
        intencion = "NO_RECONOCIDA"

    numeros = re.findall(r'\d+', texto)
    coordenadas = None
    if len(numeros) >= 2:
        f = max(0, min(4, int(numeros[0])))
        c = max(0, min(4, int(numeros[1])))
        coordenadas = (f, c)

    return {
        "intencion": intencion,
        "robot": robot,
        "coordenadas": coordenadas
    }
