"""Interfaz gráfica: carga la entrada y genera el código MiniZinc.

La aplicación NO resuelve el problema ni muestra la ubicación del concierto.
Solo genera el código .mzn, que el usuario copia y pega en MiniZinc.
No dibuja plano cartesiano (el enunciado no lo recomienda).
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from entrada import ErrorEntrada, leer_entrada
from generador import generar_mzn

EJEMPLO = """12
5
Palmira 2 3
Cali 10 2
Buga 11 0
Tulua 0 3
RioFrio 1 2"""

FORMATO = (
    "N            tamaño del cuadrado del Valle\n"
    "M            número de ciudades\n"
    "nombre X Y   una línea por ciudad\n"
    "             (el nombre puede tener espacios; X y Y van al final)"
)

COLORES = {
    "fondo": "#f3f4f8",
    "tarjeta": "#ffffff",
    "borde": "#e5e7eb",
    "texto": "#111827",
    "suave": "#6b7280",
    "acento": "#2563eb",
    "acento_oscuro": "#1d4ed8",
    "acento_deshabilitado": "#a5b4fc",
    "ok": "#15803d",
    "error": "#b91c1c",
    "codigo_fondo": "#0f172a",
    "codigo_texto": "#e2e8f0",
}

FUENTE_TEXTO = ("Segoe UI", 10)
FUENTE_TITULO = ("Segoe UI", 18, "bold")
FUENTE_PASO = ("Segoe UI", 11, "bold")
FUENTE_MONO = ("Consolas", 10)


class AplicacionConcierto(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Concierto de Benito-Bad · Generador de MiniZinc")
        self.geometry("940x860")
        self.minsize(800, 720)
        self.configure(bg=COLORES["fondo"])

        self.codigo = ""
        self.estado_var = tk.StringVar()

        self._configurar_estilos()
        self._construir()
        self._mostrar_estado("Escribe la entrada y presiona «Solucionar problema».", "suave")
        self.bind("<Control-Return>", self.solucionar)

    # ------------------------------------------------------------------
    # Estilos
    # ------------------------------------------------------------------
    def _configurar_estilos(self):
        estilo = ttk.Style(self)
        try:
            estilo.theme_use("clam")
        except tk.TclError:
            pass

        estilo.configure("Fondo.TFrame", background=COLORES["fondo"])
        estilo.configure("Tarjeta.TFrame", background=COLORES["tarjeta"])
        estilo.configure("Titulo.TLabel", background=COLORES["fondo"],
                         foreground=COLORES["texto"], font=FUENTE_TITULO)
        estilo.configure("Subtitulo.TLabel", background=COLORES["fondo"],
                         foreground=COLORES["suave"], font=FUENTE_TEXTO)
        estilo.configure("Paso.TLabel", background=COLORES["tarjeta"],
                         foreground=COLORES["texto"], font=FUENTE_PASO)
        estilo.configure("Ayuda.TLabel", background=COLORES["tarjeta"],
                         foreground=COLORES["suave"], font=FUENTE_TEXTO)
        estilo.configure("Formato.TLabel", background=COLORES["tarjeta"],
                         foreground=COLORES["texto"], font=FUENTE_MONO)

        estilo.configure("Primario.TButton", background=COLORES["acento"],
                         foreground="white", font=("Segoe UI", 10, "bold"),
                         padding=(18, 9), borderwidth=0, focusthickness=0)
        estilo.map("Primario.TButton",
                   background=[("active", COLORES["acento_oscuro"]),
                               ("disabled", COLORES["acento_deshabilitado"])],
                   foreground=[("disabled", "white")])

        estilo.configure("Secundario.TButton", font=FUENTE_TEXTO, padding=(14, 7))

    # ------------------------------------------------------------------
    # Construcción de la ventana
    # ------------------------------------------------------------------
    def _tarjeta(self, padre, titulo):
        """Crea una tarjeta blanca con un título y devuelve su contenedor."""
        tarjeta = ttk.Frame(padre, style="Tarjeta.TFrame", padding=16)
        tarjeta.pack(fill="x", pady=(0, 14))
        ttk.Label(tarjeta, text=titulo, style="Paso.TLabel").pack(anchor="w", pady=(0, 10))
        return tarjeta

    def _construir(self):
        raiz = ttk.Frame(self, style="Fondo.TFrame", padding=22)
        raiz.pack(fill="both", expand=True)

        ttk.Label(raiz, text="Concierto de Benito-Bad", style="Titulo.TLabel").pack(anchor="w")
        ttk.Label(
            raiz,
            text="Escribe las ciudades, genera el modelo y pégalo en MiniZinc para ubicar el concierto.",
            style="Subtitulo.TLabel",
        ).pack(anchor="w", pady=(2, 16))

        # Barra de estado: se empaqueta antes de las tarjetas para que siempre
        # quede visible al fondo de la ventana.
        self.etiqueta_estado = tk.Label(
            raiz, textvariable=self.estado_var, anchor="w", justify="left",
            bg=COLORES["fondo"], font=FUENTE_TEXTO, wraplength=840,
        )
        self.etiqueta_estado.pack(side="bottom", fill="x", pady=(6, 0))

        # Paso 1: formato de la entrada
        paso1 = self._tarjeta(raiz, "1  Formato de la entrada")
        ttk.Label(paso1, text=FORMATO, style="Formato.TLabel", justify="left").pack(anchor="w")

        # Paso 2: entrada
        paso2 = self._tarjeta(raiz, "2  Escribe o pega la entrada")
        self.entrada = tk.Text(
            paso2, height=6, font=FUENTE_MONO, relief="flat", borderwidth=0,
            padx=12, pady=10, bg="#f9fafb", fg=COLORES["texto"],
            highlightthickness=1, highlightbackground=COLORES["borde"],
            highlightcolor=COLORES["acento"], undo=True,
        )
        self.entrada.insert("1.0", EJEMPLO)
        self.entrada.pack(fill="x")

        acciones = ttk.Frame(paso2, style="Tarjeta.TFrame")
        acciones.pack(fill="x", pady=(12, 0))
        ttk.Button(acciones, text="Restaurar ejemplo", style="Secundario.TButton",
                   command=self.restaurar_ejemplo).pack(side="left")
        ttk.Button(acciones, text="Solucionar problema", style="Primario.TButton",
                   command=self.solucionar).pack(side="right")
        ttk.Label(acciones, text="Atajo: Ctrl + Enter", style="Ayuda.TLabel").pack(side="right", padx=12)

        # Paso 3: código de salida
        paso3 = self._tarjeta(raiz, "3  Código MiniZinc: cópialo y pégalo en MiniZinc")
        self.salida = tk.Text(
            paso3, height=11, font=FUENTE_MONO, relief="flat", borderwidth=0,
            padx=12, pady=10, bg=COLORES["codigo_fondo"], fg=COLORES["codigo_texto"],
            insertbackground=COLORES["codigo_texto"], state="disabled",
        )
        # Botones primero: así siempre se ven, aunque la ventana sea pequeña.
        acciones_salida = ttk.Frame(paso3, style="Tarjeta.TFrame")
        acciones_salida.pack(fill="x", pady=(0, 10))
        self.btn_copiar = ttk.Button(acciones_salida, text="Copiar código",
                                     style="Secundario.TButton", command=self.copiar,
                                     state="disabled")
        self.btn_copiar.pack(side="left")
        self.btn_guardar = ttk.Button(acciones_salida, text="Guardar como .mzn",
                                      style="Secundario.TButton", command=self.guardar,
                                      state="disabled")
        self.btn_guardar.pack(side="left", padx=(10, 0))

        self.salida.pack(fill="both", expand=True)

    # ------------------------------------------------------------------
    # Acciones
    # ------------------------------------------------------------------
    def _mostrar_estado(self, texto, tipo):
        colores = {"ok": COLORES["ok"], "error": COLORES["error"], "suave": COLORES["suave"]}
        self.estado_var.set(texto)
        self.etiqueta_estado.config(fg=colores.get(tipo, COLORES["texto"]))

    def _escribir_codigo(self, texto):
        self.codigo = texto
        self.salida.config(state="normal")
        self.salida.delete("1.0", "end")
        if texto:
            self.salida.insert("1.0", texto)
        self.salida.config(state="disabled")
        estado = "normal" if texto else "disabled"
        self.btn_copiar.config(state=estado)
        self.btn_guardar.config(state=estado)

    def restaurar_ejemplo(self):
        self.entrada.delete("1.0", "end")
        self.entrada.insert("1.0", EJEMPLO)
        self._mostrar_estado("Ejemplo restaurado. Presiona «Solucionar problema».", "suave")

    def solucionar(self, event=None):
        texto = self.entrada.get("1.0", "end")
        try:
            N, ciudades = leer_entrada(texto)
        except ErrorEntrada as error:
            self._escribir_codigo("")
            self._mostrar_estado(f"Revisa la entrada: {error}", "error")
            return "break"

        # Si todas las posiciones del Valle tienen una ciudad, no hay dónde
        # poner el concierto (la restricción d_i >= 1 no se puede cumplir).
        if len(ciudades) >= (N + 1) ** 2:
            self._escribir_codigo("")
            self._mostrar_estado(
                f"Sin solución: las {len(ciudades)} ciudades ocupan todas las "
                f"{(N + 1) ** 2} posiciones del Valle y no queda un lugar libre.",
                "error",
            )
            return "break"

        self._escribir_codigo(generar_mzn(N, ciudades))
        self._mostrar_estado(
            f"Código generado para {len(ciudades)} ciudades en un Valle de {N}×{N}. "
            "Cópialo y pégalo en MiniZinc.",
            "ok",
        )
        return "break"

    def copiar(self):
        self.clipboard_clear()
        self.clipboard_append(self.codigo)
        self._mostrar_estado("Código copiado. Ahora pégalo en MiniZinc.", "ok")

    def guardar(self):
        ruta = filedialog.asksaveasfilename(
            title="Guardar modelo",
            defaultextension=".mzn",
            initialfile="concierto.mzn",
            filetypes=[("Modelo MiniZinc", "*.mzn"), ("Todos los archivos", "*.*")],
        )
        if not ruta:
            return
        try:
            with open(ruta, "w", encoding="utf-8") as archivo:
                archivo.write(self.codigo)
        except OSError as error:
            messagebox.showerror("No se pudo guardar", str(error))
            return
        self._mostrar_estado(f"Modelo guardado en {ruta}", "ok")


if __name__ == "__main__":
    AplicacionConcierto().mainloop()