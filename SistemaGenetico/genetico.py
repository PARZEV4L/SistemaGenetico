import tkinter as tk
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def ejecutar_genetico_moto():
    subprocess.Popen([sys.executable, str(BASE_DIR / "geneticoMoto.py")])

def ejecutar_genetico_imagen():
    subprocess.Popen([sys.executable, str(BASE_DIR / "geneticoImagen.py")])

# Crear ventana principal
root = tk.Tk()
root.title("Menú de Sistemas Genéticos")
root.geometry("560x420")
root.minsize(520, 390)
root.configure(bg="#0B132B")

COLOR_FONDO = "#0B132B"
COLOR_TARJETA = "#1C2541"
COLOR_TEXTO = "#EAF2FF"
COLOR_SECUNDARIO = "#9FB3D8"
COLOR_BOTON_1 = "#3A506B"
COLOR_BOTON_1_HOVER = "#4A6180"
COLOR_BOTON_2 = "#5BC0BE"
COLOR_BOTON_2_HOVER = "#6FD0CE"

contenedor = tk.Frame(root, bg=COLOR_FONDO)
contenedor.pack(expand=True, fill="both", padx=24, pady=24)

tarjeta = tk.Frame(
    contenedor,
    bg=COLOR_TARJETA,
    highlightthickness=1,
    highlightbackground="#2C3E67",
    padx=28,
    pady=26,
)
tarjeta.pack(expand=True, fill="both")

titulo = tk.Label(
    tarjeta,
    text="Sistema Genetico",
    font=("Segoe UI", 22, "bold"),
    bg=COLOR_TARJETA,
    fg=COLOR_TEXTO,
)
titulo.pack(pady=(0, 8))

subtitulo = tk.Label(
    tarjeta,
    text="Selecciona el modulo que quieres ejecutar",
    font=("Segoe UI", 11),
    bg=COLOR_TARJETA,
    fg=COLOR_SECUNDARIO,
)
subtitulo.pack(pady=(0, 18))

separador = tk.Frame(tarjeta, height=1, bg="#2C3E67")
separador.pack(fill="x", pady=(0, 18))

btn_moto = tk.Button(
    tarjeta,
    text="Optimizacion de Motos",
    command=ejecutar_genetico_moto,
    width=30,
    height=2,
    font=("Segoe UI", 11, "bold"),
    bg=COLOR_BOTON_1,
    fg=COLOR_TEXTO,
    activebackground=COLOR_BOTON_1_HOVER,
    activeforeground=COLOR_TEXTO,
    bd=0,
    cursor="hand2",
)
btn_moto.pack(pady=10)

btn_imagen = tk.Button(
    tarjeta,
    text="Evolucion de Imagenes",
    command=ejecutar_genetico_imagen,
    width=30,
    height=2,
    font=("Segoe UI", 11, "bold"),
    bg=COLOR_BOTON_2,
    fg="#0B132B",
    activebackground=COLOR_BOTON_2_HOVER,
    activeforeground="#0B132B",
    bd=0,
    cursor="hand2",
)
btn_imagen.pack(pady=10)

def aplicar_hover(boton, color_base, color_hover):
    boton.bind("<Enter>", lambda _event: boton.config(bg=color_hover))
    boton.bind("<Leave>", lambda _event: boton.config(bg=color_base))

aplicar_hover(btn_moto, COLOR_BOTON_1, COLOR_BOTON_1_HOVER)
aplicar_hover(btn_imagen, COLOR_BOTON_2, COLOR_BOTON_2_HOVER)

pie = tk.Label(
    tarjeta,
    text="Algoritmos evolutivos - Menu principal",
    font=("Segoe UI", 9),
    bg=COLOR_TARJETA,
    fg="#8396BA",
)
pie.pack(pady=(18, 0))

# Ejecutar interfaz gráfica
root.mainloop()
