#########################
## CLASE : EXPORTADOR  ##
#########################

# Aquesta classe s'encarrega de generar l'informe final de diagnòstic en format de text pla (.txt).
# Recull la Topologia ja analitzada (amb els estats, les mètriques i la causa arrel detectada)
# i escriu un document estructurat que l'usuari pot guardar des de la finestra final.

from dataclasses import dataclass
from datetime import datetime
from typing import List

from dispositiu import Dispositiu
from topologia import Topologia


@dataclass  # Genera automàticament __init__ amb els atributs de configuració
class Exportador:
    """Genera un fitxer de text pla (.txt) amb el resum i el detall jeràrquic de l'anàlisi."""

# ---- CONFIGURACIÓ DE SORTIDA ----

    codificacio: str = "utf-8"  # Codificació de text per assegurar que els accents i caràcters especials
                                # (com 'ÒPTIM' o 'Ubicació') es guardin correctament al fitxer .txt

# ------------ MÈTODES ------------

    def exportar_txt(self, topologia, ruta_sortida, mode, causes_arrel):
        """Escriu el resum de causes arrel i l'arbre jeràrquic complet en un fitxer .txt."""

        if not ruta_sortida or not str(ruta_sortida).strip():
            raise ValueError("La ruta de sortida per a l'informe no pot estar buida.")
        if not topologia.arrels:
            raise ValueError("La topologia no té l'arbre construït. No es pot exportar.")

        linies = []
        data_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # CAPÇALERA DE L'INFORME
        linies.append("=" * 60)
        linies.append("INFORME D'ANÀLISI DE XARXA - PROJECTE HAR")
        linies.append("=" * 60)
        linies.append(f"Data i hora : {data_hora}")
        linies.append(f"Mode        : {mode}")
        linies.append(
            f"Llindars    : latencia_max={topologia.llindars['latencia_max']} ms | "
            f"jitter_max={topologia.llindars['jitter_max']} ms | "
            f"perdues_max={topologia.llindars['perdues_max']} %"
        )
        linies.append("")

        # RESUM DE CAUSES ARREL
        linies.append("-" * 60)
        linies.append("RESUM DE CAUSES ARREL")
        linies.append("-" * 60)

        if not causes_arrel:
            linies.append("No s'ha detectat cap incidència arrel. Tota la xarxa està en estat ÒPTIM.")
        else:
            for disp in causes_arrel:
                linies.append(
                    f"- [{disp.estat}] {disp.id} ({disp.nom}) | IP: {disp.ip} | Ubicació: {disp.ubicacio}"
                )

        linies.append("")

        # ARBRE JERÀRQUIC DE LA TOPOLOGIA
        linies.append("-" * 60)
        linies.append("ESTAT JERÀRQUIC DE LA TOPOLOGIA")
        linies.append("-" * 60)

        for arrel in topologia.arrels:
            self._formatar_node(arrel, nivell=0, linies=linies)

        linies.append("")
        linies.append("=" * 60)

        # ESCRIPTURA AL FITXER DE SORTIDA
        with open(ruta_sortida, "w", encoding=self.codificacio) as fitxer:
            fitxer.write("\n".join(linies))

    def _formatar_node(self, dispositiu: Dispositiu, nivell: int, linies: List[str]):
        """Recorre recursivament cada node i els seus fills per formatar l'arbre amb indentació."""

        prefix = ("    " * nivell) + ("|-- " if nivell > 0 else "")
        causa_txt = f" | Causa: {dispositiu.causa}" if dispositiu.causa else ""

        lat = f"{dispositiu.latencia_mitjana:.2f} ms" if dispositiu.latencia_mitjana is not None else "N/A"
        jit = f"{dispositiu.jitter:.2f} ms" if dispositiu.jitter is not None else "N/A"
        perd = f"{dispositiu.perdues:.1f} %" if dispositiu.perdues is not None else "N/A"

        linies.append(
            f"{prefix}{dispositiu.id} - {dispositiu.nom} ({dispositiu.ip}) "
            f"[{dispositiu.estat}{causa_txt}] "
            f"(Latència: {lat}, Jitter: {jit}, Pèrdues: {perd})"
        )

        # Cridem recursivament el mètode per a cada fill augmentant el nivell d'indentació
        for fill in dispositiu.fills:
            self._formatar_node(fill, nivell + 1, linies)