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

    def construir_arbre(self):

        """Enllaça cada dispositiu amb el seu pare i els seus fills, i detecta les arrels."""

        if not self.dispositius:
            raise ValueError("El diccionari de dispositius està buit, no es pot construir la topologia.")

        # NETEJA DE DADES ANTERIORS
        self.arrels.clear()

        for clau_id, disp in self.dispositius.items():
            if disp.id != clau_id:
                raise ValueError(f"La clau '{clau_id}' no coincideix amb l'ID intern del dispositiu '{disp.id}'.")
            
            disp.pare = None
            disp.fills.clear()

        # ENLLAÇ PARE-FILL
        for disp in self.dispositius.values():
            if disp.id_pare is None:
                self.arrels.append(disp)
                    # Si no té pare, és un node arrel i l'afegim a la llista d'arrels
            else:
                if disp.id_pare not in self.dispositius:
                    raise ValueError(f"El dispositiu '{disp.id}' apunta a un pare inexistent: '{disp.id_pare}'.")
                
                node_pare = self.dispositius[disp.id_pare]  # Només sabem l'id del pare, així que el busquem al diccionari de dispositius.
                disp.pare = node_pare
                node_pare.fills.append(disp)

        # VERIFICACIÓ DE NODE ARREL
        if not self.arrels:
            raise ValueError("No s'ha trobat cap node arrel (tots els dispositius tenen id_pare).")

        # EVITEM BUCLES INFINITS
        self._validar_sense_bucles()

    def _validar_sense_bucles(self):

        """Recorre l'arbre des de les arrels per assegurar que no hi ha bucles ni nodes desconnectats."""

        visitats = set()

        def recorre(dispositiu):
            if dispositiu.id in visitats:
                raise ValueError(f"S'ha detectat un bucle a la topologia al voltant de '{dispositiu.id}'.")
            
            visitats.add(dispositiu.id)

            for fill in dispositiu.fills:
                recorre(fill)

        for arrel in self.arrels:
            recorre(arrel)

        # Si el total de nodes visitats des de les arrels és menor que el total de dispositius,
        # vol dir que hi ha un grup d'equips formant un bucle tancat separat de les arrels

        if len(visitats) != len(self.dispositius):
            raise ValueError("S'han detectat dispositius desconnectats o formant un bucle aïllat.")

    def obtenir_dispositiu(self, id_dispositiu):

        """Retorna el Dispositiu amb l'ID indicat, o None si no existeix."""

        return self.dispositius.get(id_dispositiu)

    def obtenir_tots_els_dispositius(self):

        """Retorna una còpia de la llista amb tots els dispositius de la xarxa."""
        
        return list(self.dispositius.values())