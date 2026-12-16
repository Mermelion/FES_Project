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
    
# ------------- CAMPS -------------

    # Camps obligatoris que han de tenir cada tipus de fitxer JSON
    camps_config = ("id", "nom", "tipus", "ip", "ubicacio")  # No posem node_pare perquè és opcional
    camps_llindars = ("latencia_max", "jitter_max", "perdues_max")

# ------------ MÈTODES ------------

    def llegir_json(self, ruta):
        """Obre el fitxer JSON i retorna les dades natives."""
        
        try:
            with open(ruta, "r", encoding="utf-8") as fitxer:
                dades = json.load(fitxer)
        except FileNotFoundError:
            raise ValueError(f"No s'ha trobat el fitxer: {ruta}")
        except json.JSONDecodeError as e:
            raise ValueError(f"El fitxer no té un format JSON vàlid: (línia {e.lineno}, columna {e.colno}). Error: {e.msg}")
        
        if not isinstance(dades, dict):
            raise ValueError("El fitxer ha de contenir un objecte JSON.")
        
        return dades

    def carregar_llindars(self, ruta):
        """Llegeix i valida el fitxer JSON de llindars."""
        
        dades_llindars = self.llegir_json(ruta)
        llindars = {}
        
        for llindar in self.camps_llindars:
            if llindar not in dades_llindars:
                raise ValueError(f"Falta el camp obligatori '{llindar}' al fitxer de llindars.")
            
            valor = dades_llindars[llindar]
            if isinstance(valor, bool) or not isinstance(valor, (int, float)) or valor < 0:
                raise ValueError(f"El camp '{llindar}' ha de ser un número positiu.")
            
            llindars[llindar] = float(valor)
            
        if dades_llindars["perdues_max"] > 100:
            raise ValueError(f"El llindar 'perdues_max' no pot superar el 100% (rebut: {dades_llindars['perdues_max']}).")
        
        return llindars

    def carregar_dispositius(self, ruta):
        """Llegeix el JSON de xarxa i retorna un diccionari {id: Dispositiu} per a Topologia."""

        dades_xarxa = self.llegir_json(ruta)

        if "dispositius" not in dades_xarxa:
            raise ValueError("El fitxer ha de contenir la clau principal 'dispositius'.")

        llista_equips = dades_xarxa["dispositius"]
        if not isinstance(llista_equips, list) or not llista_equips:
            raise ValueError("El camp 'dispositius' ha de ser una llista no buida.")

        dispositius = {}
        for equip in llista_equips:
            disp = self._crear_i_validar_dispositiu(equip, dispositius)
            dispositius[disp.id] = disp

        return dispositius

    def _crear_i_validar_dispositiu(self, equip, dispositius_existents):
        """Valida un diccionari del JSON i el converteix en un objecte Dispositiu."""
        
        if not isinstance(equip, dict):
            raise ValueError("Cada element de 'dispositius' ha de ser un diccionari.")

        # Netegem possibles espais accidentals a les claus (ex: "node_pare  " -> "node_pare")
        equip_net = {str(clau).strip(): valor for clau, valor in equip.items()}

        for config in self.camps_config:
            if config not in equip_net or equip_net[config] is None or not str(equip_net[config]).strip():
                raise ValueError(f"Falta el camp obligatori '{config}' en el dispositiu '{equip_net.get('id')}'.")

        id_disp = str(equip_net["id"]).strip()
        if id_disp in dispositius_existents:
            raise ValueError(f"Identificador de dispositiu duplicat: '{id_disp}'.")

        ip_str = str(equip_net["ip"]).strip()
        try:
            ipaddress.ip_address(ip_str)  # Comprova si és una adreça IP vàlida (IPv4 o IPv6)
        except ValueError:
            raise ValueError(f"Adreça IP invàlida '{ip_str}' al dispositiu '{id_disp}'.")

        raw_pare = equip_net.get("node_pare")
        
        if raw_pare is None or str(raw_pare).strip() == "":
            id_pare = None
        else:
            id_pare = str(raw_pare).strip()

        return Dispositiu(
            id=id_disp,
            nom=str(equip_net["nom"]).strip(),
            tipus=str(equip_net["tipus"]).strip(),
            ip=ip_str,
            ubicacio=str(equip_net["ubicacio"]).strip(),
            id_pare=id_pare,
        )