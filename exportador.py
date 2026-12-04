#########################
## CLASE : EXPORTADOR  ##
#########################

# Aquesta classe s'encarrega de generar l'informe final de diagnòstic en format de text pla (.txt).
# Recull la Topologia ja analitzada (amb els estats, les mètriques i la causa arrel detectada)
# i escriu un document estructurat que l'usuari pot guardar des de la finestra final.

from dataclasses import dataclass


@dataclass  # Genera automàticament __init__ amb els atributs de configuració
class Exportador:
    """Genera un fitxer de text pla (.txt) amb el resum i el detall jeràrquic de l'anàlisi."""

# ---- CONFIGURACIÓ DE SORTIDA ----

    codificacio: str = "utf-8"  # Codificació de text per assegurar que els accents i caràcters especials
                                # (com 'ÒPTIM' o 'Ubicació') es guardin correctament al fitxer .txt

# ------------ MÈTODES ------------

# ENCARA FALTA (exportar_txt, _formatar_node...)