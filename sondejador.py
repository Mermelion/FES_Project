#########################
##  CLASE : SONDEJADOR ##
#########################

# Aquesta classe s'encarrega de fer les proves de connectivitat (sondeig) a cada dispositiu de la xarxa.
# Inclou les dues modalitats previstes a la memòria del projecte:
#   1. Sondeig real: envia paquets ping reals (ICMP) a les adreces IP de cada dispositiu.
#   2. Sondeig simulat: genera temps de resposta aleatoris però realistes per poder provar l'aplicació
#      sense necessitat de tenir una xarxa física real muntada.

from dataclasses import dataclass
from abc import ABC, abstractmethod
import platform
import random
import re
import subprocess
from typing import List, Optional
from dispositiu import Dispositiu
from topologia import Topologia

@dataclass  # Genera automàticament __init__ amb els atributs de configuració del sondeig
class Sondejador(ABC):
    """Gestiona l'execució dels sondejos (reals o simulats) sobre els dispositius."""

    # ABC (abstract base class) indica que aquesta classe és abstracta -> només pot instanciar el sondejador simulat i el real.

# ---- PARÀMETRES DE CONFIGURACIÓ DEL SONDEIG ----

    num_paquets: int = 4        # Nombre de paquets ping que s'enviaran a cada dispositiu (per defecte 4, com a Windows/Linux)
    timeout_s:   float = 1.0    # Temps màxim d'espera (en segons) per rebre la resposta de cada paquet abans de donar-lo per perdut

    # Si es modifiqués algun dels valors anteriors:
    def __post_init__(self):
        if self.num_paquets <= 0:
            raise ValueError("El nombre de paquets ha de ser superior a 0.")
        if self.timeout_s <= 0:
            raise ValueError("El timeout ha de ser superior a 0.")

# ------------ MÈTODES ------------

    @abstractmethod
    def sondejar_dispositiu(self, dispositiu):
        """Envia 'num_paquets' a un dispositiu i retorna la llista de temps en ms (o None si es perd)."""

        pass
            # utilitzem pass perquè aquesta funció és abstracta
            # i serà implementada a les subclasses SondejadorReal i SondejadorSimulat

    def sondejar_xarxa(self, topologia):
        """Recorre tots els dispositius de la topologia, els sondeja i actualitza les seves mètriques."""
        
        for disp in topologia.obtenir_tots_els_dispositius():
            mostres = self.sondejar_dispositiu(disp)
            disp.registrar_mostres(mostres, self.num_paquets)


@dataclass
class SondejadorReal(Sondejador):
    """Executa pings reals contra la IP de cada dispositiu usant el sistema operatiu."""

    def sondejar_dispositiu(self, dispositiu):
        mostres: List[Optional[float]] = []
        es_windows = platform.system().lower() == "windows"

        for _ in range(self.num_paquets):
            # Preparem la comanda segons el sistema operatiu (1 sol paquet per iteració)
            if es_windows:
                comanda = ["ping", "-n", "1", "-w", str(int(self.timeout_s * 1000)), dispositiu.ip]
            else:
                comanda = ["ping", "-c", "1", "-W", str(int(max(1, self.timeout_s))), dispositiu.ip]

            try:
                resultat = subprocess.run(
                    comanda,
                    capture_output = True,          # Guarda el text de sortida i error en resultat.stdout i resultat.stderr
                    text = True,                    # Indica que volem el text en lloc de bytes
                    timeout = self.timeout_s + 1.0  # Afegim 1 segon extra per evitar que el SO es quedi penjat
                )
                if resultat.returncode == 0:
                    temps_ms = self._extreure_temps_ms(resultat.stdout)
                    mostres.append(temps_ms)
                else:
                    mostres.append(None)  # Paquet perdut o host inaccessible
            except (subprocess.TimeoutExpired, OSError):
                mostres.append(None)

        return mostres

    def _extreure_temps_ms(self, sortida_ping: str) -> Optional[float]:
        """Busca dins el text del ping el valor numèric de temps."""
        
        # Agafa el temps dintre de la resposta del ping de estructura (exemple): Reply from 8.8.8.8: bytes=32 time=14.2 ms TTL=117
        coincidencia = re.search(r"(?:time|tiempo)[=<]\s*(\d+(?:[.,]\d+)?)\s*ms", sortida_ping, re.IGNORECASE)
        if coincidencia:
            valor_text = coincidencia.group(1).replace(",", ".")
            return float(valor_text)
        return None


@dataclass
class SondejadorSimulat(Sondejador):
    """Genera temps de resposta simulats per fer proves sense necessitat de xarxa real."""

    latencia_base_ms: float = 12.0   # Latència mitjana normal d'un equip sa
    prob_perdua:      float = 0.05   # Probabilitat (0.0 a 1.0) de perdre un paquet aïllat
    ids_caiguts:      Optional[List[str]] = None  # Llista d'IDs que simularem totalment caiguts
    
    def __post_init__(self):
        super().__post_init__()
        if not (0.0 <= self.prob_perdua <= 1.0):
            raise ValueError("La probabilitat de pèrdua ha d'estar entre 0.0 i 1.0.")
        if self.latencia_base_ms < 0:
            raise ValueError("La latència base no pot ser negativa.")

    def sondejar_dispositiu(self, dispositiu):
        # Si l'equip està a la llista de caiguts (o algun dels seus pares ho està), perd tots els paquets
        if self._te_algun_avantpassat_caigut(dispositiu):
            return [None] * self.num_paquets

        mostres = []
        for _ in range(self.num_paquets):
            # Si el numero aleatori és menor que la probabilitat de pèrdua, considerem el paquet com a perdut
            if random.random() < self.prob_perdua:  #random.random() retorna un float entre 0.0 i 1.0
                mostres.append(None)
            else:
                # Afegim una petita variació aleatòria perquè hi hagi jitter realista
                variacio = random.uniform(-3.0, 5.0)
                mostres.append(round(max(0.5, self.latencia_base_ms + variacio), 2))

        return mostres

    def _te_algun_avantpassat_caigut(self, dispositiu):
        """Comprova si aquest dispositiu o qualsevol node superior (pare, avi...) està marcat com a caigut."""
        
        if not self.ids_caiguts:
            return False

        # Recorrem l'arbre de dependències cap amunt per veure si algun node està a la llista de caiguts
        actual: Optional[Dispositiu] = dispositiu
        while actual is not None:
            if actual.id in self.ids_caiguts:
                return True
            actual = actual.pare
        return False