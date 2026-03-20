import tkinter as tk
from tkinter import Label, Button, Canvas
import random as rd
import time
import requests
from PIL import Image, ImageTk

# Parámetros del problema
num_generaciones = 15
tamano_poblacion = 10
prob_mutacion = 0.4
vel_min = 3
vel_max = 25
ocup_max = 2
maletas_max = 2
masa_base = 600  
masa_ocupante = 60
masa_maleta = 15
umbral_destruccion = 2500  

# URL de la imagen de la moto
url_imagen = "https://images.vexels.com/media/users/3/243498/isolated/preview/a768ad17e4e979c7b2235c1c8b3f8118-cruiser-motorbike-filled-stroke.png?width=800"

def descargar_imagen(url, tamano):
    try:
        respuesta = requests.get(url, stream=True, timeout=10)
        respuesta.raise_for_status()
        imagen = Image.open(respuesta.raw).convert("RGBA")
        imagen = imagen.resize(tamano)
        return ImageTk.PhotoImage(imagen)
    except (requests.RequestException, OSError):
        return None

class MotoGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulación de Moto")
        self.root.geometry("700x560")
        self.root.minsize(660, 520)
        self.root.configure(bg="#0F172A")

        self.contenedor = tk.Frame(root, bg="#0F172A", padx=20, pady=20)
        self.contenedor.pack(fill="both", expand=True)

        self.titulo = Label(
            self.contenedor,
            text="Evolución Genética de Moto",
            font=("Segoe UI", 18, "bold"),
            bg="#0F172A",
            fg="#E2E8F0",
        )
        self.titulo.pack(pady=(0, 12))

        self.canvas = Canvas(
            self.contenedor,
            width=620,
            height=300,
            bg="#9AD0F5",
            highlightthickness=1,
            highlightbackground="#1E293B",
        )
        self.canvas.pack(fill="both", expand=True)

        self.panel_info = tk.Frame(self.contenedor, bg="#1E293B", padx=12, pady=10)
        self.panel_info.pack(side="bottom", fill="x", pady=(12, 0))

        self.label_info = Label(
            self.panel_info,
            text="Presiona 'Simular' para empezar",
            font=("Segoe UI", 10),
            bg="#1E293B",
            fg="#E2E8F0",
            justify="left",
            anchor="w",
        )
        self.label_info.pack(fill="x")

        self.panel_botones = tk.Frame(self.contenedor, bg="#0F172A")
        self.panel_botones.pack(side="bottom", fill="x", pady=(14, 0))

        self.btn_simular = Button(
            self.panel_botones,
            text="Simular siguiente generación",
            command=self.simular_generaciones,
            font=("Segoe UI", 10, "bold"),
            bg="#0284C7",
            fg="#F8FAFC",
            activebackground="#0369A1",
            activeforeground="#F8FAFC",
            bd=0,
            padx=16,
            pady=8,
            cursor="hand2",
        )
        self.btn_simular.pack(side="left")

        self.btn_reiniciar = Button(
            self.panel_botones,
            text="Reiniciar simulación",
            command=self.reiniciar_simulacion,
            font=("Segoe UI", 10, "bold"),
            bg="#334155",
            fg="#F8FAFC",
            activebackground="#475569",
            activeforeground="#F8FAFC",
            bd=0,
            padx=16,
            pady=8,
            cursor="hand2",
        )
        self.btn_reiniciar.pack(side="left", padx=(10, 0))
        
        self.moto_img = descargar_imagen(url_imagen, (90, 60))  # Descargar imagen de la moto
        self.poblacion = self.crear_poblacion()
        self.generacion = 0
        self.animando = False
        self.dibujar_escena_base()

    def reiniciar_simulacion(self):
        if self.animando:
            return
        self.poblacion = self.crear_poblacion()
        self.generacion = 0
        self.canvas.delete("all")
        self.dibujar_escena_base()
        self.label_info.config(text="Simulación reiniciada. Presiona 'Simular siguiente generación'.")

    def dibujar_escena_base(self):
        ancho = int(self.canvas.winfo_width())
        alto = int(self.canvas.winfo_height())
        if ancho <= 1:
            ancho = 620
        if alto <= 1:
            alto = 300

        y_cielo = int(alto * 0.64)
        y_cesped = int(alto * 0.80)
        y_carretera = int(alto * 0.82)

        self.canvas.create_rectangle(0, 0, ancho, y_cielo, fill="#BFE6FF", outline="")
        self.canvas.create_oval(ancho - 90, 16, ancho - 30, 76, fill="#FDE047", outline="")
        self.canvas.create_rectangle(0, y_cielo, ancho, y_cesped, fill="#7CC576", outline="")
        self.canvas.create_rectangle(0, y_carretera, ancho, alto, fill="#4B5563", outline="")

        y_linea = int(alto * 0.90)
        for inicio in range(20, ancho, 80):
            self.canvas.create_rectangle(inicio, y_linea, inicio + 40, y_linea + 6, fill="#E5E7EB", outline="")

    def crear_moto_dibujada(self, x, y):
        # Dibujo de respaldo cuando no hay conexión para descargar la imagen
        etiqueta = "moto_sprite"
        self.canvas.create_oval(x, y + 35, x + 18, y + 53, fill="black", outline="", tags=(etiqueta,))
        self.canvas.create_oval(x + 42, y + 35, x + 60, y + 53, fill="black", outline="", tags=(etiqueta,))
        self.canvas.create_line(x + 10, y + 40, x + 24, y + 24, fill="#222", width=3, tags=(etiqueta,))
        self.canvas.create_line(x + 24, y + 24, x + 44, y + 24, fill="#222", width=3, tags=(etiqueta,))
        self.canvas.create_line(x + 44, y + 24, x + 50, y + 40, fill="#222", width=3, tags=(etiqueta,))
        self.canvas.create_line(x + 26, y + 24, x + 20, y + 16, fill="#222", width=3, tags=(etiqueta,))
        self.canvas.create_line(x + 40, y + 24, x + 50, y + 18, fill="#222", width=3, tags=(etiqueta,))
        self.canvas.create_line(x + 50, y + 18, x + 58, y + 20, fill="#222", width=2, tags=(etiqueta,))
        self.canvas.create_rectangle(x + 22, y + 18, x + 40, y + 24, fill="#0b5394", outline="", tags=(etiqueta,))

        return etiqueta
    
    def crear_individuo(self):
        # Población inicial más exigente para evitar éxito demasiado temprano
        velocidad = rd.randint(vel_min, vel_max)
        ocupantes = rd.randint(1, ocup_max)
        maletas = rd.randint(1, maletas_max)
        return [velocidad, ocupantes, maletas]
    
    def crear_poblacion(self):
        return [self.crear_individuo() for _ in range(tamano_poblacion)]

    def calcular_fitness(self, individuo):
        velocidad, ocupantes, maletas = individuo
        masa_total = masa_base + (ocupantes * masa_ocupante) + (maletas * masa_maleta)
        fuerza = masa_total * velocidad
        # Regla principal: cualquier individuo que se destruye es peor que uno exitoso.
        exceso_fuerza = max(0.0, fuerza - umbral_destruccion)
        if exceso_fuerza > 0:
            # Penalización alta para empujar la evolución hacia soluciones viables.
            score = 1000.0 + (exceso_fuerza / 10.0) + (velocidad * 0.5)
        else:
            # Entre los viables, priorizar mejor rendimiento con carga moderada.
            utilidad = (velocidad * 1.6) + (ocupantes * 1.2) + (maletas * 0.8)
            score = -utilidad
        return score, fuerza

    def es_exitoso(self, individuo):
        _, fuerza = self.calcular_fitness(individuo)
        return fuerza <= umbral_destruccion
    
    def seleccionar_mejores(self):
        return sorted(self.poblacion, key=lambda ind: self.calcular_fitness(ind)[0])[:4]
    
    def cruzar(self, padre1, padre2):
        v1, o1, m1 = padre1
        v2, o2, m2 = padre2
        
        hijo1_velocidad = max(vel_min, min(vel_max, int((v1 + v2) / 2) + rd.randint(-4, 4)))
        hijo1_ocupantes = max(1, min(ocup_max, rd.choice([o1, o2]) + rd.randint(-1, 1)))
        hijo1_maletas = max(0, min(maletas_max, rd.choice([m1, m2]) + rd.randint(-1, 1)))

        hijo2_velocidad = max(vel_min, min(vel_max, int((v1 + v2) / 2) + rd.randint(-4, 4)))
        hijo2_ocupantes = max(1, min(ocup_max, rd.choice([o1, o2]) + rd.randint(-1, 1)))
        hijo2_maletas = max(0, min(maletas_max, rd.choice([m1, m2]) + rd.randint(-1, 1)))

        return [[hijo1_velocidad, hijo1_ocupantes, hijo1_maletas], [hijo2_velocidad, hijo2_ocupantes, hijo2_maletas]]
    
    def mutar(self, individuo):
        if rd.random() < prob_mutacion:
            individuo[0] = max(vel_min, min(vel_max, individuo[0] + rd.randint(-3, 3)))
        if rd.random() < prob_mutacion:
            individuo[1] = max(1, min(ocup_max, individuo[1] + rd.randint(-1, 1)))
        if rd.random() < prob_mutacion:
            individuo[2] = max(0, min(maletas_max, individuo[2] + rd.randint(-1, 1)))
        return individuo
    
    def simular_generaciones(self):
        if self.animando:
            return

        if self.generacion < num_generaciones:
            self.canvas.delete("all")
            self.dibujar_escena_base()
            print(f"\nGeneración {self.generacion}:")
            for individuo in self.poblacion:
                fitness, fuerza = self.calcular_fitness(individuo)
                print(f"  Vehículo -> Velocidad: {individuo[0]} m/s, Ocupantes: {individuo[1]}, Maletas: {individuo[2]}, Fuerza: {fuerza}")
            
            ordenados = sorted(self.poblacion, key=lambda ind: self.calcular_fitness(ind)[0])
            mejor_individuo = ordenados[0]
            individuo_representativo = ordenados[len(ordenados) // 2]
            exitos = sum(1 for ind in self.poblacion if self.es_exitoso(ind))
            tasa_exito = (exitos / tamano_poblacion) * 100.0
            self.mover_moto(individuo_representativo)
            
            padres = self.seleccionar_mejores()
            nueva_poblacion = padres[:2].copy()  # elitismo: conservar 2 mejores
            while len(nueva_poblacion) < tamano_poblacion:
                padre1, padre2 = rd.sample(padres, 2)
                hijos = self.cruzar(padre1, padre2)
                nueva_poblacion.extend([self.mutar(hijos[0]), self.mutar(hijos[1])])
            
            self.poblacion = nueva_poblacion[:tamano_poblacion]
            self.generacion += 1
        else:
            self.label_info.config(text="Simulación finalizada. Usa 'Reiniciar simulación' para volver a entrenar.")
    
    def mover_moto(self, individuo, resumen=""):
        self.animando = True
        self.btn_simular.config(state="disabled")
        self.btn_reiniciar.config(state="disabled")

        velocidad, ocupantes, maletas = individuo
        fitness, fuerza = self.calcular_fitness(individuo)
        resultado = (
            f"Generación: {self.generacion} (individuo representativo)\n"
            f"Vel: {velocidad} m/s, Pasajeros: {ocupantes}, Maletas: {maletas}\n"
            f"Fuerza: {fuerza} N"
        )
        if resumen:
            resultado = f"{resultado}\n{resumen}"
        self.label_info.config(text=resultado)
        y_moto = int(self.canvas.winfo_height() * 0.64)
        if y_moto < 170:
            y_moto = 170
        
        if self.moto_img is not None:
            # Contorno claro detrás de la imagen para mejorar contraste sobre la carretera
            self.canvas.create_rectangle(44, y_moto + 8, 146, y_moto + 66, outline="#F8FAFC", width=2)
            moto = self.canvas.create_image(50, y_moto, image=self.moto_img, anchor=tk.NW)
        else:
            moto = self.crear_moto_dibujada(50, y_moto)
            self.label_info.config(text=resultado + "\n(Usando moto de respaldo: sin conexión a imagen)")
        
        limite_x = max(360, self.canvas.winfo_width() - 170)
        # Acelerar animación: 5x más rápido
        for x in range(50, limite_x, max(1, velocidad)):
            self.canvas.move(moto, max(1, velocidad), 0)
            self.root.update()
            time.sleep(0.01)  # Was 0.05, now 5x faster
        
        if fuerza > umbral_destruccion:
            # FALLO: Moto se destruyó por exceso de fuerza
            self.canvas.create_rectangle(0, 0, self.canvas.winfo_width(), self.canvas.winfo_height(), fill="#FFE0E0", outline="")
            self.dibujar_escena_base()
            if self.moto_img is not None:
                self.canvas.create_rectangle(44, y_moto + 8, 146, y_moto + 66, outline="#F8FAFC", width=2)
                self.canvas.create_image(50, y_moto, image=self.moto_img, anchor=tk.NW)
            else:
                self.crear_moto_dibujada(50, y_moto)
            self.canvas.create_oval(limite_x + 10, y_moto + 26, limite_x + 60, y_moto + 76, fill="#DC2626", outline="#991B1B", width=3)
            self.canvas.create_text(limite_x + 35, y_moto + 40, text="✗", font=("Arial", 32, "bold"), fill="white")
            self.label_info.config(text=resultado + "\n❌ FALLO: Fuerza excedida (se destruyó)")
        else:
            # ÉXITO: Moto completó el recorrido exitosamente
            self.canvas.create_rectangle(0, 0, self.canvas.winfo_width(), self.canvas.winfo_height(), fill="#E0F2E0", outline="")
            self.dibujar_escena_base()
            if self.moto_img is not None:
                self.canvas.create_rectangle(44, y_moto + 8, 146, y_moto + 66, outline="#F8FAFC", width=2)
                self.canvas.create_image(50, y_moto, image=self.moto_img, anchor=tk.NW)
            else:
                self.crear_moto_dibujada(50, y_moto)
            self.canvas.create_oval(limite_x + 10, y_moto + 26, limite_x + 60, y_moto + 76, fill="#16A34A", outline="#15803D", width=3)
            self.canvas.create_text(limite_x + 35, y_moto + 40, text="✓", font=("Arial", 32, "bold"), fill="white")
            self.label_info.config(text=resultado + "\n✅ ÉXITO: Completó sin destruirse")

        self.animando = False
        self.btn_simular.config(state="normal")
        self.btn_reiniciar.config(state="normal")

if __name__ == "__main__":
    root = tk.Tk()
    app = MotoGUI(root)
    root.mainloop()
