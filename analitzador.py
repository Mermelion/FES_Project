##########################
## CLASE : ANALITZADOR  ##
##########################

# Aquesta classe és el cervell del diagnòstic de la xarxa.
# S'encarregarà de dues feines principals sobre els dispositius ja sondejats:
#   1. Comparar les mètriques de cada equip (latència, jitter, pèrdues) amb els llindars
#      per classificar el seu estat individual en: "ÒPTIM", "DEGRADAT" o "CAIGUT".
#   2. Recórrer l'arbre de dependències cap amunt (enllaços 'pare') per distingir si una falla
#      és l'origen del problema ("ARREL") o si és conseqüència d'un node superior ("COLATERAL").

from dataclasses import dataclass
from typing import Dict


@dataclass  # Genera automàticament __init__ amb els atributs de la classe
class Analitzador:
    """Processa les mètriques dels dispositius i aïlla la causa arrel de les incidències."""

# ---- REGLES DE QUALITAT DE L'USUARI ----

    llindars: Dict[str, float]  # Diccionari amb els valors màxims admissibles carregats del JSON
                                # Claus esperades: "latencia_max", "jitter_max", "perdues_max"

# ------------ MÈTODES ------------

# ENCARA FALTA (diagnosticar_xarxa, classificar_estat, determinar_causa, obtenir_causes_arrel...)