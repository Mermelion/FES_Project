#########################
##  CLASE : DISPOSITIU ##
#########################

# Tots els dispositius de la xarxa seran un objecte d'aquesta clase
# Els dispositius s'enllacen entre si (forman relacions pare-fill)
# Aquests enllaços formen l'arbre de dependència

from dataclasses import dataclass, field
from math import isfinite
from typing import Optional, List

# **from dataclasses import dataclass** ens facilitarà la manera d'escriure el codi de la classe
# Genera automàticament el __init__, fent que no s'hagi d'escriure self. per tots els elements

# **from typing import Optional, List** Optional ens permetrà indicar que una variable pot ser del tipus indicat o None
# List ens permetrà indicar que una variable és una llista de valors del tipus indicat


@dataclass  # Genera automàticament __init__ amb els atributs de la classe
class Dispositiu:
    """Representació d'un node de la xarxa."""

# ---- DADES DE L'INVENTARI JSON ----

    id:       str                   # Identificador del dispositiu
    nom:      str                   # Nom descriptiu del dispositiu
    tipus:    str                   # Categoria del dispositiu (router, switch...)
    ip:       str                   # Adreça IPv4 assignada al dispositiu
    ubicacio: str                   # Ubicació dins de l'edifici
    id_pare:  Optional[str] = None  # id del node del que depèn
        # si id_pare és None, el dispositiu és un node arrel
        # Optiona[str] equival a str | None. = None indica que el valor per defecte és None

# -------- ENLLAÇ A L'ARBRE --------

    pare: Optional["Dispositiu"] = field(default = None, repr = False)
        # Cada node tindrà la opció de pare. Serveix per indicar a quin node depèn. Si no en té, serà None.

        # Optional["Dispositiu"] indica que pare guarda un objecte de tipus Dispositiu o None. S'ha de posar entre cometes
        # perquè encara no s'ha definit la classe Dispositiu

        # repr = False serveix per evitar bucles a la hora de mostrar l'objecte per pantalla.
        # Si no es posa, quan es mostri un dispositiu, mostrarà el pare, i aquest tornarà a mostrar el fill, i així infinitament.

    fills: List["Dispositiu"] = field(default_factory = list, repr = False)
        # Cada node tindrà la opció de fills. Serveix per guardar els nodes que depenen d'aquest. Si no en té, serà una llista buida.

        # List["Dispositiu"] indica que fills guarda una llista d'objectes de tipus Dispositiu. S'ha de posar entre cometes perquè
        # perquè encara no s'ha definit la classe Dispositiu

        # default_factory = list indica que el valor per defecte és una llista (buida). Si no es posa, tots els objectes compartirien
        # la mateixa llista.

# ----- RESULTATS DE L'ANÀLISI -----

# Posarem tots els camps en None per defecte, ja que encara no s'han analitzat

    mostres_ms:         List[float]     = field(default_factory = list)  # Temps (ms) de cada ping rebut
    disponibilitat:     Optional[float] = None  # % de pings respostos
    perdues:            Optional[float] = None  # % de pings perduts
    latencia_mitjana:   Optional[float] = None  # Latència mitjana (ms)
    jitter:             Optional[float] = None  # Variació de la latència (ms)
    estat:              Optional[str]   = None  # Estat del dispositiu (ÒPTIM, DEGRADAT O CAIGUT)
    causa:              Optional[str]   = None  # Causa de l'estat del dispositiu (ARREL O COLATERAL)

# ------------ MÈTODES ------------

    def _validar_mostra(self, temps_ms):

        """Comprova que el temps de resposta sigui un nombre finit i no negatiu."""

        if isinstance(temps_ms, bool) or not isinstance(temps_ms, (int, float)):
            raise ValueError("El temps de resposta ha de ser un nombre.")
        
        if isinstance(temps_ms, float) and not isfinite(temps_ms):
            raise ValueError("El temps de resposta ha de ser finit.")
        
        if temps_ms < 0:
            raise ValueError("El temps de resposta no pot ser negatiu.")

    def registrar_mostra(self, temps_ms):

        """Valida un ping rebut i l'afegeix a l'històric intern _mostres_ms."""

        self._validar_mostra(temps_ms)
        self.mostres_ms.append(float(temps_ms))

    def registrar_mostres(self, mostres: List[Optional[float]], paquets_enviats: int):
       
        """Rep la llista de pings del Sondejador (amb floats o None), els registra i calcula mètriques."""
        
        self.mostres_ms.clear()
        for mostra in mostres:
            if mostra is not None:
                self.registrar_mostra(mostra)
        self.calcular_metriques(paquets_enviats)

    def obtenir_mostres(self):

        """Retorna una còpia de la llista de mostres per protegir l'històric intern."""

        return self.mostres_ms.copy()

    def calcular_metriques(self, paquets_enviats):

        """Calcula disponibilitat, pèrdues, latència mitjana i jitter a partir de les mostres."""

        if paquets_enviats <= 0:
            raise ValueError("El nombre de paquets enviats ha de ser superior a 0.")

        paquets_rebuts = len(self.mostres_ms)

        # CÀLCUL DE DISPONIBILITAT I PÈRDUES
        self.disponibilitat = (paquets_rebuts / paquets_enviats) * 100.0
        self.perdues = 100.0 - self.disponibilitat

        # CÀLCUL DE LATÈNCIA MITJANA
        if paquets_rebuts > 0:
            self.latencia_mitjana = sum(self.mostres_ms) / paquets_rebuts
        else:
            self.latencia_mitjana = None

        # CÀLCUL DE JITTER
        if paquets_rebuts >= 2:
            diferencies = []    

            for i in range(paquets_rebuts - 1):
                diferencies.append(abs(self.mostres_ms[i + 1] - self.mostres_ms[i]))
                    # Mesura quant varia el temps de resposta entre un ping i el següent

            self.jitter = sum(diferencies) / len(diferencies)
        else:
            if paquets_rebuts == 1:
                self.jitter = 0.0
            else:
                self.jitter = None