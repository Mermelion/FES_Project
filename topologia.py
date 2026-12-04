#########################
##  CLASE : TOPOLOGIA  ##
#########################

# Aquesta classe gestiona l'estructura global de la xarxa.
# Rep els dispositius creats pel Lector i s'encarregarà d'enllaçar els pares i els fills
# per construir l'arbre jeràrquic i comprovar que no hi hagi errors (com bucles o pares inexistents).

from dataclasses import dataclass, field
from typing import Dict, List
from dispositiu import Dispositiu  # Importem la classe Dispositiu del fitxer dispositiu.py


@dataclass  # Genera automàticament el __init__ amb els atributs de la classe
class Topologia:
    """Representació de l'arbre jeràrquic complet de la xarxa."""

# ---- DADES PRINCIPALS DE LA XARXA ----

    dispositius: Dict[str, Dispositiu]  # Diccionari amb tots els dispositius indexats pel seu 'id'
                                        # Exemple: {"RTR-01": obj_router, "SW-01": obj_switch}
                                        # Guardar-los en un diccionari permet buscar qualsevol equip al segon per ID

    llindars: Dict[str, float]          # Diccionari amb els valors límit llegits del fitxer de llindars
                                        # Claus: "latencia_max", "jitter_max", "perdues_max"

# ---- ESTRUCTURA DE L'ARBRE ----

    arrels: List[Dispositiu] = field(default_factory=list, init=False)
        # Llista dels dispositius principals que estan a dalt de tot de la xarxa (els que tenen id_pare = None)
        # Posem init=False perquè l'usuari no els passa en crear la Topologia, sinó que s'ompliran sols
        # quan més endavant fem el mètode de construir l'arbre

# ------------ MÈTODES ------------

# ENCARA FALTA (Construir arbre, validar sense cicles, reiniciar estats...)