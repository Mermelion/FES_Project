#########################
##   CLASE : LECTOR    ##
#########################

# Aquesta clase permet llegir els json carregats per l'usuari
# Amb les dades llegides crearà dispositius

import json

class Lector:
    """Llegeix un fitxer JSON (configuració o llindars) i un objecte Dispositiu."""

    # Camps obligatoris que han de tenir cada tipus de fitxer JSON
    camps_config = ("id", "nom", "tipus", "ip", "ubicacio") # No posem el node pare perquè no és obligatori
    camps_llindars = ("latencia_max", "jitter_max", "perdues_max")

def llegir_json(ruta):
    try:
        with open(ruta, "r", encoding="utf-8") as fitxer:
            dades=json.load(fitxer)
    except FileNotFoundError:
        raise ValueError(f"No s'ha trobat el fitxer: {ruta}")
    except json.JSONDecodeError:
        raise ValueError("El fitxer no té un format JSON vàlid (error de sintaxi).")
    