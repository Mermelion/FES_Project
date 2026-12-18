####################################
## CLASE : FINESTRAPRINCIPALGUI   ##
####################################

# Aquesta classe gestiona la interfície gràfica del projecte HAR amb Tkinter.
# Segueix un flux seqüencial de 4 pantalles idèntiques tant per al mode Real com per al Simulat:
#   1. Selecció de mode (Real o Simulat)
#   2. Càrrega dels fitxers JSON (dispositius i llindars)
#   3. Pantalla de càrrega mentre s'executa el sondeig i l'anàlisi
#   4. Vista jeràrquica dels resultats amb opció d'exportar l'informe a .txt

import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Optional

from analitzador import Analitzador
from exportador import Exportador
from lector import Lector
from sondejador import SondejadorReal, SondejadorSimulat
from topologia import Topologia


class FinestraPrincipalGUI(tk.Tk):
    """Finestra principal de l'aplicació HAR amb 4 pantalles seqüencials."""

# ------------ CONSTRUCTOR ------------

    def __init__(self):
        super().__init__()
        self.title("HAR - Eina d'Anàlisi de Xarxes")
        self.geometry("880x560")
        self.minsize(760, 480)

        # Dades que es van omplint al llarg de les 4 pantalles
        self.mode: str = "Simulat"
        self.ruta_dispositius: Optional[str] = None
        self.ruta_llindars: Optional[str] = None
        self.topologia: Optional[Topologia] = None
        self.analitzador: Optional[Analitzador] = None

        # Contenidor únic que buidem i reomplim en canviar de pantalla
        self.contenidor = ttk.Frame(self, padding=20)
        self.contenidor.pack(fill=tk.BOTH, expand=True)

        self.mostrar_pantalla_mode()

# ------------ MÈTODES AUXILIARS ------------

    def _netejar_contenidor(self):
        """Elimina tots els widgets actuals abans de dibuixar la pantalla següent."""

        for widget in self.contenidor.winfo_children():
            widget.destroy()

# ------------ PANTALLA 1: SELECCIÓ DE MODE ------------

    def mostrar_pantalla_mode(self):
        """Mostra la pantalla inicial per triar entre mode Simulat i mode Real."""

        self._netejar_contenidor()

        ttk.Label(
            self.contenidor,
            text="HAR - Eina d'Anàlisi de Xarxes",
            font=("Segoe UI", 18, "bold"),
        ).pack(pady=(30, 10))

        ttk.Label(
            self.contenidor,
            text="Selecciona el mode de sondeig per iniciar el diagnòstic:",
            font=("Segoe UI", 11),
        ).pack(pady=(0, 30))

        marc_botons = ttk.Frame(self.contenidor)
        marc_botons.pack(pady=10)

        ttk.Button(
            marc_botons,
            text="Mode Simulat (sense xarxa real)",
            width=32,
            command=lambda: self._seleccionar_mode("Simulat"),
        ).grid(row=0, column=0, padx=15, pady=10, ipady=10)

        ttk.Button(
            marc_botons,
            text="Mode Real (pings ICMP)",
            width=32,
            command=lambda: self._seleccionar_mode("Real"),
        ).grid(row=0, column=1, padx=15, pady=10, ipady=10)

    def _seleccionar_mode(self, mode: str):
        self.mode = mode
        self.mostrar_pantalla_carrega_fitxers()

# ------------ PANTALLA 2: CÀRREGA DE JSONS ------------

    def mostrar_pantalla_carrega_fitxers(self):
        """Permet a l'usuari seleccionar els fitxers JSON de dispositius i llindars."""

        self._netejar_contenidor()

        ttk.Label(
            self.contenidor,
            text=f"Càrrega de fitxers JSON (Mode: {self.mode})",
            font=("Segoe UI", 15, "bold"),
        ).pack(pady=(10, 25))

        marc_fitxers = ttk.Frame(self.contenidor)
        marc_fitxers.pack(fill=tk.X, padx=40)

        # Selecció del JSON de dispositius
        ttk.Label(marc_fitxers, text="Fitxer d'inventari (dispositius):").grid(
            row=0, column=0, sticky=tk.W, pady=8
        )
        self.lbl_disp = ttk.Label(
            marc_fitxers,
            text=self.ruta_dispositius or "Cap fitxer seleccionat",
            foreground="black" if self.ruta_dispositius else "gray",
        )
        self.lbl_disp.grid(row=0, column=1, sticky=tk.W, padx=15)
        ttk.Button(marc_fitxers, text="Examinar...", command=self._triar_dispositius).grid(
            row=0, column=2, pady=8
        )

        # Selecció del JSON de llindars
        ttk.Label(marc_fitxers, text="Fitxer de llindars (QoS):").grid(
            row=1, column=0, sticky=tk.W, pady=8
        )
        self.lbl_llindars = ttk.Label(
            marc_fitxers,
            text=self.ruta_llindars or "Cap fitxer seleccionat",
            foreground="black" if self.ruta_llindars else "gray",
        )
        self.lbl_llindars.grid(row=1, column=1, sticky=tk.W, padx=15)
        ttk.Button(marc_fitxers, text="Examinar...", command=self._triar_llindars).grid(
            row=1, column=2, pady=8
        )

        # Botons de navegació
        marc_accions = ttk.Frame(self.contenidor)
        marc_accions.pack(pady=40)

        ttk.Button(
            marc_accions,
            text="← Tornar",
            command=self.mostrar_pantalla_mode,
        ).grid(row=0, column=0, padx=15)

        ttk.Button(
            marc_accions,
            text="Iniciar anàlisi →",
            command=self._iniciar_analisi,
        ).grid(row=0, column=1, padx=15)

    def _triar_dispositius(self):
        ruta = filedialog.askopenfilename(
            title="Selecciona el JSON de dispositius",
            filetypes=[("Fitxers JSON", "*.json"), ("Tots els fitxers", "*.*")],
        )
        if ruta:
            self.ruta_dispositius = ruta
            self.lbl_disp.config(text=ruta, foreground="black")

    def _triar_llindars(self):
        ruta = filedialog.askopenfilename(
            title="Selecciona el JSON de llindars",
            filetypes=[("Fitxers JSON", "*.json"), ("Tots els fitxers", "*.*")],
        )
        if ruta:
            self.ruta_llindars = ruta
            self.lbl_llindars.config(text=ruta, foreground="black")

# ------------ PANTALLA 3: PANTALLA DE CÀRREGA ------------

    def _iniciar_analisi(self):
        """Valida que els fitxers estiguin seleccionats i llança l'anàlisi en un fil secundari."""

        if not self.ruta_dispositius or not self.ruta_llindars:
            messagebox.showwarning(
                "Fitxers incomplets",
                "Has de seleccionar tant el fitxer de dispositius com el de llindars.",
            )
            return

        self._netejar_contenidor()

        ttk.Label(
            self.contenidor,
            text=f"Analitzant la xarxa en mode {self.mode}...",
            font=("Segoe UI", 14, "bold"),
        ).pack(pady=(80, 15))

        barra = ttk.Progressbar(self.contenidor, mode="indeterminate", length=400)
        barra.pack(pady=10)
        barra.start(12)

        ttk.Label(
            self.contenidor,
            text="Executant el sondeig i determinant la causa arrel...",
            foreground="gray",
        ).pack(pady=10)

        # Executem el flux en un fil separat perquè la finestra de Tkinter no es congeli
        fil = threading.Thread(target=self._executar_flux_analisi, daemon=True)
        fil.start()

    def _executar_flux_analisi(self):
        """Connecta Lector -> Topologia -> Sondejador -> Analitzador."""

        try:
            lector = Lector()
            dispositius = lector.carregar_dispositius(self.ruta_dispositius)
            llindars = lector.carregar_llindars(self.ruta_llindars)

            xarxa = Topologia(dispositius=dispositius, llindars=llindars)
            xarxa.construir_arbre()

            if self.mode == "Real":
                sondejador = SondejadorReal()
            else:
                # Si existeix SW-P1 al JSON d'exemple, el simulem caigut per veure l'efecte cascada
                ids_caiguts = ["SW-P1"] if "SW-P1" in dispositius else []
                sondejador = SondejadorSimulat(ids_caiguts=ids_caiguts)

            sondejador.sondejar_xarxa(xarxa)

            analitzador = Analitzador(llindars=llindars)
            analitzador.diagnosticar_xarxa(xarxa)

            self.topologia = xarxa
            self.analitzador = analitzador

            # Tornem al fil principal de Tkinter per dibuixar la pantalla 4
            self.after(0, self.mostrar_pantalla_resultats)

        except Exception as error:
            missatge = str(error)
            self.after(0, lambda m=missatge: self._gestionar_error_analisi(m))

    def _gestionar_error_analisi(self, missatge: str):
        messagebox.showerror("Error durant l'anàlisi", missatge)
        self.mostrar_pantalla_carrega_fitxers()

# ------------ PANTALLA 4: RESULTATS I EXPORTACIÓ ------------

    def mostrar_pantalla_resultats(self):
        """Mostra el resum de causes arrel, l'arbre jeràrquic i el botó d'exportació a .txt."""

        self._netejar_contenidor()

        causes_arrel = self.analitzador.obtenir_causes_arrel(self.topologia)
        if causes_arrel:
            resum = "Causes arrel detectades: " + ", ".join(
                f"{disp.id} ({disp.estat})" for disp in causes_arrel
            )
            color_resum = "#b91c1c"
        else:
            resum = "Tota la xarxa es troba en estat ÒPTIM."
            color_resum = "#15803d"

        ttk.Label(
            self.contenidor,
            text=f"Resultats de l'anàlisi ({self.mode})",
            font=("Segoe UI", 15, "bold"),
        ).pack(anchor=tk.W, pady=(0, 5))

        ttk.Label(
            self.contenidor,
            text=resum,
            font=("Segoe UI", 10, "bold"),
            foreground=color_resum,
        ).pack(anchor=tk.W, pady=(0, 12))

        # Taula jeràrquica (Treeview) per visualitzar l'arbre pare-fill
        columnes = ("ip", "estat", "causa", "latencia", "jitter", "perdues")
        arbre = ttk.Treeview(self.contenidor, columns=columnes, show="tree headings", height=15)

        arbre.heading("#0", text="Dispositiu")
        arbre.heading("ip", text="IP")
        arbre.heading("estat", text="Estat")
        arbre.heading("causa", text="Causa")
        arbre.heading("latencia", text="Latència (ms)")
        arbre.heading("jitter", text="Jitter (ms)")
        arbre.heading("perdues", text="Pèrdues (%)")

        arbre.column("#0", width=230)
        arbre.column("ip", width=110, anchor=tk.CENTER)
        arbre.column("estat", width=90, anchor=tk.CENTER)
        arbre.column("causa", width=90, anchor=tk.CENTER)
        arbre.column("latencia", width=100, anchor=tk.CENTER)
        arbre.column("jitter", width=90, anchor=tk.CENTER)
        arbre.column("perdues", width=90, anchor=tk.CENTER)

        arbre.tag_configure("ÒPTIM", foreground="#15803d")
        arbre.tag_configure("DEGRADAT", foreground="#b45309")
        arbre.tag_configure("CAIGUT", foreground="#b91c1c")

        def inserir_node(disp, id_pare_tv=""):
            lat = f"{disp.latencia_mitjana:.2f}" if disp.latencia_mitjana is not None else "N/A"
            jit = f"{disp.jitter:.2f}" if disp.jitter is not None else "N/A"
            perd = f"{disp.perdues:.1f}" if disp.perdues is not None else "N/A"

            id_tv = arbre.insert(
                id_pare_tv,
                tk.END,
                text=f"{disp.id} - {disp.nom}",
                values=(disp.ip, disp.estat, disp.causa or "-", lat, jit, perd),
                tags=(disp.estat,),
                open=True,
            )
            for fill in disp.fills:
                inserir_node(fill, id_tv)

        for arrel in self.topologia.arrels:
            inserir_node(arrel)

        arbre.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        # Botons inferiors
        marc_botons = ttk.Frame(self.contenidor)
        marc_botons.pack(fill=tk.X)

        ttk.Button(
            marc_botons,
            text="← Nova anàlisi",
            command=self.mostrar_pantalla_mode,
        ).pack(side=tk.LEFT)

        ttk.Button(
            marc_botons,
            text="Exportar informe (.txt)",
            command=self._exportar_informe,
        ).pack(side=tk.RIGHT)

    def _exportar_informe(self):
        """Obre el diàleg per guardar l'informe .txt mitjançant la classe Exportador."""

        ruta = filedialog.asksaveasfilename(
            title="Guardar informe de diagnòstic",
            defaultextension=".txt",
            filetypes=[("Fitxer de text", "*.txt")],
            initialfile="informe_HAR.txt",
        )
        if not ruta:
            return

        try:
            causes_arrel = self.analitzador.obtenir_causes_arrel(self.topologia)
            exportador = Exportador()
            exportador.exportar_txt(self.topologia, ruta, self.mode, causes_arrel)
            messagebox.showinfo(
                "Exportació completada",
                f"Informe guardat correctament a:\n{ruta}",
            )
        except Exception as error:
            messagebox.showerror("Error en exportar", str(error))