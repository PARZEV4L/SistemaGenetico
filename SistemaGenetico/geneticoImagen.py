import numpy as np
import matplotlib.pyplot as plt
import requests
from PIL import Image
import random as rd
import tkinter as tk
from tkinter import Label, Button
from io import BytesIO
import threading
from multiprocessing import Pool

# ============================================================
# PARÁMETROS GLOBALES
# ============================================================

url_imagen = "https://www.biografiasyvidas.com/biografia/l/fotos/lennon_john_1.jpg"

# Escalas progresivas: primero aprende estructura general y luego detalle
escalas = [16, 32, 64, 128]

# Generaciones por escala
generaciones_por_escala = {
    16: 200,   # Menos generaciones para la primera escala
    32: 400,
    64: 600,
    128: 1200  # Más generaciones en la última escala
}

# Tamaño de población
tam_poblacion = 80

# Número de élites que pasan intactos
elite = 8

# ============================================================
# FUNCIONES DE IMAGEN
# ============================================================

def descargar_imagen(url):
    """
    Descarga la imagen original desde internet y la devuelve como objeto PIL en RGB.
    """
    headers = {"User-Agent": "Mozilla/5.0"}
    respuesta = requests.get(url, timeout=15, headers=headers)
    respuesta.raise_for_status()
    imagen = Image.open(BytesIO(respuesta.content)).convert("RGB")
    return imagen


def redimensionar_array(img_array, tamano):
    """
    Redimensiona un arreglo NumPy (imagen) usando LANCZOS para mejor calidad.
    """
    img = Image.fromarray(img_array)
    img = img.resize((tamano, tamano), Image.LANCZOS)
    return np.array(img, dtype=np.uint8)


def redimensionar_pil(img_pil, tamano):
    """
    Redimensiona una imagen PIL con LANCZOS.
    """
    return img_pil.resize((tamano, tamano), Image.LANCZOS)


def ampliar_para_mostrar(img_array, escala=4):
    """
    Amplía una imagen para visualizarla mejor en pantalla.
    Esto mejora la apariencia visual, aunque no agrega detalle real.
    """
    img = Image.fromarray(img_array)
    img = img.resize((img.width * escala, img.height * escala), Image.LANCZOS)
    return np.array(img, dtype=np.uint8)


# ============================================================
# FUNCIONES DEL ALGORITMO GENÉTICO
# ============================================================

def generar_imagen_aleatoria(tamano):
    """
    Genera un individuo aleatorio.
    Cada individuo es una imagen RGB de tamaño tamano x tamano.
    """
    return np.random.randint(0, 256, (tamano, tamano, 3), dtype=np.uint8)


def calcular_adaptacion(individuo, modelo):
    """
    Calcula la calidad del individuo comparándolo con la imagen objetivo.
    Se usa el error cuadrático medio (MSE) y se devuelve negativo
    para que 'más alto' signifique 'mejor'.
    """
    diferencia = individuo.astype(np.float32) - modelo.astype(np.float32)
    mse = np.mean(diferencia ** 2)
    return -mse


def calcular_adaptacion_paralela(individuo, modelo):
    """
    Versión paralelizada para calcular la adaptación.
    """
    return calcular_adaptacion(individuo, modelo)


def seleccion_torneo(poblacion, modelo, k=5):
    """
    Selección por torneo:
    toma k individuos al azar y devuelve el mejor de ellos.
    """
    candidatos = rd.sample(poblacion, k)
    candidatos.sort(key=lambda ind: calcular_adaptacion(ind, modelo), reverse=True)
    return candidatos[0]


def cruce_bloques(padre1, padre2):
    """
    Cruce por bloques:
    copia un rectángulo aleatorio del padre2 sobre una copia del padre1.
    Conserva mejor las estructuras visuales que el cruce pixel a pixel.
    """
    hijo = padre1.copy()
    h, w, _ = hijo.shape

    x1 = rd.randint(0, h - 2)
    y1 = rd.randint(0, w - 2)
    x2 = rd.randint(x1 + 1, h)
    y2 = rd.randint(y1 + 1, w)

    hijo[x1:x2, y1:y2] = padre2[x1:x2, y1:y2]
    return hijo


def mutacion_suave(individuo, modelo, prob_mutacion=0.3, num_pixeles=40):
    """
    Aplica mutación suave:
    - algunas veces acerca el pixel al modelo real,
    - otras veces solo lo altera un poco con ruido pequeño.
    """
    hijo = individuo.copy()

    if rd.random() < prob_mutacion:
        for _ in range(num_pixeles):
            x = rd.randint(0, hijo.shape[0] - 1)
            y = rd.randint(0, hijo.shape[1] - 1)

            if rd.random() < 0.7:
                # Mutación guiada hacia la imagen objetivo
                nuevo_pixel = (
                    0.85 * hijo[x, y].astype(np.float32) +
                    0.15 * modelo[x, y].astype(np.float32)
                )
                ruido = np.random.randint(-8, 9, 3)
                hijo[x, y] = np.clip(nuevo_pixel + ruido, 0, 255).astype(np.uint8)
            else:
                # Mutación aleatoria suave
                ruido = np.random.randint(-20, 21, 3)
                hijo[x, y] = np.clip(
                    hijo[x, y].astype(np.int32) + ruido,
                    0,
                    255
                ).astype(np.uint8)

    return hijo


def sembrar_poblacion_desde_mejor(mejor_prev, tamano_nuevo, tam_poblacion):
    """
    Toma el mejor individuo de una escala anterior,
    lo amplía al nuevo tamaño y crea una nueva población a partir de él
    agregando pequeñas variaciones.
    """
    base = redimensionar_array(mejor_prev, tamano_nuevo)
    poblacion = [base.copy()]

    for _ in range(tam_poblacion - 1):
        variante = base.copy()

        # Agregar pequeñas perturbaciones para mantener diversidad
        num_cambios = max(20, tamano_nuevo // 2)
        for _ in range(num_cambios):
            x = rd.randint(0, tamano_nuevo - 1)
            y = rd.randint(0, tamano_nuevo - 1)
            ruido = np.random.randint(-15, 16, 3)
            variante[x, y] = np.clip(
                variante[x, y].astype(np.int32) + ruido,
                0,
                255
            ).astype(np.uint8)

        poblacion.append(variante)

    return poblacion


def evolucionar_poblacion(poblacion, modelo, generaciones, elite=8, callback_estado=None):
    """
    Ejecuta la evolución para una escala concreta.
    Devuelve el mejor individuo y el historial del fitness.
    """
    historial = []

    for generacion in range(generaciones):
        poblacion.sort(key=lambda ind: calcular_adaptacion(ind, modelo), reverse=True)

        mejor = poblacion[0]
        mejor_fit = calcular_adaptacion(mejor, modelo)
        historial.append(mejor_fit)

        if generacion % 50 == 0:
            mensaje = f"Generación {generacion + 1}/{generaciones} | Fitness: {mejor_fit:.2f}"
            print(mensaje)
            if callback_estado:
                callback_estado(mensaje)

        # Elitismo
        nueva_poblacion = [ind.copy() for ind in poblacion[:elite]]

        while len(nueva_poblacion) < len(poblacion):
            padre1 = seleccion_torneo(poblacion, modelo, k=5)
            padre2 = seleccion_torneo(poblacion, modelo, k=5)

            hijo = cruce_bloques(padre1, padre2)

            # La mutación disminuye un poco con el tiempo
            prob = max(0.05, 0.35 * (1 - generacion / generaciones))
            hijo = mutacion_suave(hijo, modelo, prob_mutacion=prob, num_pixeles=50)

            nueva_poblacion.append(hijo)

        poblacion = nueva_poblacion

    poblacion.sort(key=lambda ind: calcular_adaptacion(ind, modelo), reverse=True)
    return poblacion[0], historial


def evolucion_multiescala(url, escalas, generaciones_por_escala, tam_poblacion, elite, callback_estado=None):
    """
    Evoluciona la imagen por varias escalas:
    16 -> 32 -> 64 -> 128
    """
    imagen_original_pil = descargar_imagen(url)

    mejor_global = None
    historial_total = []

    for i, escala in enumerate(escalas):
        mensaje = f"Trabajando escala {escala}x{escala}"
        print(mensaje)
        if callback_estado:
            callback_estado(mensaje)

        modelo_pil = redimensionar_pil(imagen_original_pil, escala)
        modelo = np.array(modelo_pil, dtype=np.uint8)

        if mejor_global is None:
            poblacion = [generar_imagen_aleatoria(escala) for _ in range(tam_poblacion)]
        else:
            poblacion = sembrar_poblacion_desde_mejor(mejor_global, escala, tam_poblacion)

        # En las primeras escalas no convergemos, solo estabilizamos la forma
        generaciones = generaciones_por_escala[escala]
        if escala != escalas[-1]:  # Si no es la última escala
            generaciones //= 2  # Menos generaciones en las primeras escalas

        mejor_global, historial = evolucionar_poblacion(
            poblacion,
            modelo,
            generaciones,
            elite=elite,
            callback_estado=callback_estado
        )

        historial_total.extend(historial)

    modelo_final = np.array(redimensionar_pil(imagen_original_pil, escalas[-1]), dtype=np.uint8)

    return modelo_final, mejor_global, historial_total


# ============================================================
# INTERFAZ / EJECUCIÓN
# ============================================================

def ejecutar_proceso():
    """
    Ejecuta toda la evolución en un hilo separado para que la interfaz no se bloquee.
    """
    try:
        btn_imagen.config(state="disabled")
        estado_var.set("Iniciando proceso...")

        modelo, mejor_individuo, historial = evolucion_multiescala(
            url_imagen,
            escalas,
            generaciones_por_escala,
            tam_poblacion,
            elite,
            callback_estado=actualizar_estado
        )

        # Ampliación solo para mostrar mejor
        modelo_mostrar = ampliar_para_mostrar(modelo, escala=4)
        evolucionada_mostrar = ampliar_para_mostrar(mejor_individuo, escala=4)

        plt.figure(figsize=(12, 4))

        plt.subplot(1, 2, 1)
        plt.title("Imagen Original")
        plt.imshow(modelo_mostrar, interpolation="lanczos")
        plt.axis("off")

        plt.subplot(1, 2, 2)
        plt.title("Imagen Evolucionada")
        plt.imshow(evolucionada_mostrar, interpolation="lanczos")
        plt.axis("off")

        plt.tight_layout()
        plt.show()

        estado_var.set("Proceso terminado.")
    except Exception as e:
        estado_var.set(f"Error: {e}")
        print("Error:", e)
    finally:
        btn_imagen.config(state="normal")


def iniciar_evolucion_imagen():
    """
    Lanza el proceso en un hilo para no congelar Tkinter.
    """
    hilo = threading.Thread(target=ejecutar_proceso, daemon=True)
    hilo.start()


def actualizar_estado(texto):
    """
    Actualiza el texto de estado en la interfaz.
    """
    estado_var.set(texto)


# ============================================================
# VENTANA TKINTER
# ============================================================

root = tk.Tk()
root.title("Evolución de Imágenes")
root.geometry("460x260")

label = Label(root, text="Evolución multiescala de imágenes", font=("Arial", 13))
label.pack(pady=15)

descripcion = Label(
    root,
    text="Escalas: 16 → 32 → 64 → 128",
    justify="center"
)
descripcion.pack(pady=10)

btn_imagen = Button(root, text="Iniciar evolución", command=iniciar_evolucion_imagen)
btn_imagen.pack(pady=10)

estado_var = tk.StringVar()
estado_var.set("Esperando inicio...")

estado_label = Label(root, textvariable=estado_var, wraplength=400, justify="center")
estado_label.pack(pady=15)

root.mainloop()