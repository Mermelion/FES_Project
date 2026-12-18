#########################
## CLASE : ANALITZADOR ##
#########################

# Aquesta classe és el cervell del diagnòstic de la xarxa.
# S'encarregarà de dues feines principals sobre els dispositius ja sondejats:
#   1. Comparar les mètriques de cada equip (latència, jitter, pèrdues) amb els llindars
#      per classificar el seu estat individual en: "ÒPTIM", "DEGRADAT" o "CAIGUT".
#   2. Recórrer l'arbre de dependències cap amunt (enllaços 'pare') per distingir si una falla
#      és l'origen del problema ("ARREL") o si és conseqüència d'un node superior ("COLATERAL").

from dataclasses import dataclass
from typing import Dict

from dispositiu import Dispositiu
from topologia import Topologia


@dataclass  # Genera automàticament __init__ amb els atributs de la classe
class Analitzador:
    """Processa les mètriques dels dispositius i aïlla la causa arrel de les incidències."""

# ---- REGLES DE QUALITAT DE L'USUARI ----

    llindars: Dict[str, float]  # Diccionari amb els valors màxims admissibles carregats del JSON
                                # Claus esperades: "latencia_max", "jitter_max", "perdues_max"

# ------------ MÈTODES ------------

    def diagnosticar_xarxa(self, topologia):
        """Executa el diagnostic sobre tots els dipositius de la topologia."""
        
        dispositius = topologia.obtenir_tots_els_dispositius()
    
        # Primera pasada: classifiquem l'estat de cada dispositiu
        for disp in dispositius:
            disp.estat = self.classificar_estat(disp)
           
        # Segona pasada: determinem la causa de l'estat 
        for disp in dispositius:
            disp.causa = self.determinar_causa(disp)
            
    def classificar_estat(self, dispositiu):
        """Comparació de les mètriques amb els llindars"""
        
        for clau in ("latencia_max", "jitter_max", "perdues_max"):
            if clau not in self.llindars:
                raise ValueError(f"Falta el llindar obligatori '{clau}' a l'Analitzador.")
        
        if dispositiu.perdues is None:
            raise ValueError(f"El dispositiu '{dispositiu.id}' encara no s'ha sondejat.")
        
        latencia_max = self.llindars["latencia_max"]
        jitter_max = self.llindars["jitter_max"]
        perdues_max = self.llindars["perdues_max"]
        
        # Si el dispositiu no rep cap paquet o si no te latencia (les dos condicions son equivalents)
        if dispositiu.perdues >= 100.0 or dispositiu.latencia_mitjana is None:
            return "CAIGUT"
        
        if (
            dispositiu.latencia_mitjana > latencia_max or
            dispositiu.jitter > jitter_max or
            dispositiu.perdues > perdues_max
        ):
            return "DEGRADAT"
        
        return "ÒPTIM"

    def determinar_causa(self, dispositiu):
        """Determina la causa a partir de l'arbre de dependències"""
        
        if dispositiu.estat == "ÒPTIM":
            return None  # Els dispositius òptims no tenen causa
        
        # Si el dispositiu no és pare però no és òptim, la causa es colateral
        actual = dispositiu.pare
        while actual is not None:
            # Si el pare del dispositiu està caigut, la causa de que estigui serà col·lateral
            if dispositiu.estat == "CAIGUT" and actual.estat == "CAIGUT":
                return "COLATERAL"

            # Si el pare no és òptim i el dispositiu està degradat, és causa col·lateral
            if dispositiu.estat == "DEGRADAT" and actual.estat in ("CAIGUT","DEGRADAT"):
                return "COLATERAL"

            actual = actual.pare  # Pujem un nivell més amunt en l'arbre de dependències
        
        return "ARREL"  # Si no te pare i no és òptim, aquest disposiitu és la causa del problema
    
    def obtenir_causes_arrel(self, topologia):
        """Retorna una llista amb els dispositius que són la causa arrel de les incidències."""
        
        causes_arrel = []
        for dispositiu in topologia.obtenir_tots_els_dispositius():
            if dispositiu.causa == "ARREL":
                causes_arrel.append(dispositiu)
        return causes_arrel