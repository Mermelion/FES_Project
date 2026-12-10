#########################
##   CLASE : LECTOR    ##
#########################

# Aquesta classe permet llegir els json carregats per l'usuari
# Amb les dades llegides crearà dispositius

import ipaddress
import json
from typing import Dict
from dispositiu import Dispositiu


class Lector:
    """Llegeix un fitxer JSON (configuració o llindars) i crea objectes Dispositiu."""

    # Camps obligatoris que han de tenir cada tipus de fitxer JSON
    camps_config = ("id", "nom", "tipus", "ip", "ubicacio")  # No posem node_pare perquè és opcional
    camps_llindars = ("latencia_max", "jitter_max", "perdues_max")

    def llegir_json(self, ruta):
        """Obre el fitxer JSON i retorna les dades natives."""
        try:
            with open(ruta, "r", encoding="utf-8") as fitxer:
                return json.load(fitxer)
        except FileNotFoundError:
            raise ValueError(f"No s'ha trobat el fitxer: {ruta}")
        except json.JSONDecodeError:
            raise ValueError("El fitxer no té un format JSON vàlid (error de sintaxi).")

    def carregar_llindars(self, ruta) -> Dict[str, float]:
        """Llegeix i valida el fitxer JSON de llindars."""
        dades = self.llegir_json(ruta)

        if not isinstance(dades, dict):
            raise ValueError("El fitxer de llindars ha de contenir un objecte JSON (diccionari).")

        llindars: Dict[str, float] = {}
        for camp in self.camps_llindars:
            if camp not in dades:
                raise ValueError(f"Falta el camp obligatori '{camp}' al fitxer de llindars.")
            valor = dades[camp]
            if isinstance(valor, bool) or not isinstance(valor, (int, float)) or valor < 0:
                raise ValueError(f"El camp '{camp}' ha de ser un número positiu.")
            llindars[camp] = float(valor)

        return llindars

    def carregar_dispositius(self, ruta) -> Dict[str, Dispositiu]:
        """Llegeix el JSON de xarxa i retorna un diccionari {id: Dispositiu} per a Topologia."""
        dades = self.llegir_json(ruta)

        if not isinstance(dades, dict) or "dispositius" not in dades:
            raise ValueError("El fitxer ha de contenir la clau principal 'dispositius'.")

        llista_equips = dades["dispositius"]
        if not isinstance(llista_equips, list) or not llista_equips:
            raise ValueError("El camp 'dispositius' ha de ser una llista no buida.")

        dispositius: Dict[str, Dispositiu] = {}

        for equip in llista_equips:
            disp = self._crear_i_validar_dispositiu(equip, dispositius)
            dispositius[disp.id] = disp

        return dispositius

    def _crear_i_validar_dispositiu(self, equip, dispositius_existents: Dict[str, Dispositiu]) -> Dispositiu:
        """Valida un diccionari del JSON i el converteix en un objecte Dispositiu."""
        if not isinstance(equip, dict):
            raise ValueError("Cada element de 'dispositius' ha de ser un diccionari.")

        # Netegem possibles espais accidentals a les claus (ex: "node_pare  " -> "node_pare")
        equip_net = {str(k).strip(): v for k, v in equip.items()}

        for camp in self.camps_config:
            if camp not in equip_net or equip_net[camp] is None or not str(equip_net[camp]).strip():
                raise ValueError(f"Falta el camp obligatori '{camp}' en un dels dispositius.")

        id_disp = str(equip_net["id"]).strip()
        if id_disp in dispositius_existents:
            raise ValueError(f"Identificador de dispositiu duplicat: '{id_disp}'.")

        ip_str = str(equip_net["ip"]).strip()
        try:
            ipaddress.ip_address(ip_str)
        except ValueError:
            raise ValueError(f"Adreça IP invàlida '{ip_str}' al dispositiu '{id_disp}'.")

        raw_pare = equip_net.get("node_pare")
        id_pare = None if (raw_pare is None or str(raw_pare).strip() == "") else str(raw_pare).strip()

        return Dispositiu(
            id=id_disp,
            nom=str(equip_net["nom"]).strip(),
            tipus=str(equip_net["tipus"]).strip(),
            ip=ip_str,
            ubicacio=str(equip_net["ubicacio"]).strip(),
            id_pare=id_pare,
        )