#########################
##  CLASE : SONDEJADOR ##
#########################

# Aquesta classe s'encarrega de fer les proves de connectivitat (sondeig) a cada dispositiu de la xarxa.
# Inclou les dues modalitats previstes a la memòria del projecte:
#   1. Sondeig real: envia paquets ping reals (ICMP) a les adreces IP de cada dispositiu.
#   2. Sondeig simulat: genera temps de resposta aleatoris però realistes per poder provar l'aplicació
#      sense necessitat de tenir una xarxa física real muntada.

from dataclasses import dataclass

@dataclass  # Genera automàticament __init__ amb els atributs de configuració del sondeig
class Sondejador:
    """Gestiona l'execució dels sondejos (reals o simulats) sobre els dispositius."""

# ---- PARÀMETRES DE CONFIGURACIÓ DEL SONDEIG ----

    num_paquets: int = 4        # Nombre de paquets ping que s'enviaran a cada dispositiu (per defecte 4, com a Windows/Linux)
    timeout_s:   float = 1.0    # Temps màxim d'espera (en segons) per rebre la resposta de cada paquet abans de donar-lo per perdut

# ------------ MÈTODES ------------

# ENCARA FALTA (sondejar_xarxa, executar_ping_real, simular_mostres...)