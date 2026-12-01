"""Lógica pura de NEON RACE (Fase 4).

Este módulo NO llama a input() ni a print(): recibe datos, los procesa y
devuelve resultados. La interacción con la persona y la comunicación por
sockets viven en juego.py, server.py y client.py.
"""

import random

# Un solo mapa de teclas por jugador; se usa en local, servidor y cliente.
TECLAS = (
    {"A": -1, "D": 1},  # Jugador 1
    {"J": -1, "L": 1},  # Jugador 2
)


def crear_estado(cantidad_jugadores=1, carriles=2, max_turnos=60):
    """Crea el estado de la partida usando listas y diccionarios."""
    if cantidad_jugadores == 2 and carriles == 2:
        carriles = 4

    jugadores = []
    for indice in range(cantidad_jugadores):
        jugadores.append({
            "nombre": "Jugador {}".format(indice + 1),
            "carril": 1 if indice == 0 else carriles,
            "puntaje": 0,
            "escudo": 0,
            "velocidad": 0,
            "teclas": dict(TECLAS[indice]),
        })

    return {
        "modo": "local" if cantidad_jugadores == 1 else "multijugador",
        "turno": 0,
        "max_turnos": max_turnos,
        "carriles": carriles,
        "jugadores": jugadores,
        "obstaculo": None,
        "item": None,
        "eventos": [],
        "terminado": False,
        "motivo": "",
    }


def validar_jugada(estado, indice_jugador, jugada):
    """Valida formato y reglas. Devuelve (es_valida, mensaje)."""
    jugadores = estado["jugadores"]
    if not isinstance(indice_jugador, int) or not 0 <= indice_jugador < len(jugadores):
        return False, "No existe ese jugador."

    jugador = jugadores[indice_jugador]
    teclas = jugador["teclas"]
    texto = str(jugada).strip().upper()

    if texto not in teclas:
        opciones = ", ".join(sorted(teclas))
        return False, "Jugada '{}' no válida. Usa {}.".format(texto or "(vacía)", opciones)

    destino = jugador["carril"] + teclas[texto]
    if destino < 1 or destino > estado["carriles"]:
        return False, "No puedes salir de la pista (carriles del 1 al {}).".format(
            estado["carriles"]
        )

    return True, "Jugada válida."


def mover_jugador(estado, indice_jugador, jugada):
    """Mueve a un jugador. Esta única función sirve para los dos jugadores."""
    jugador = estado["jugadores"][indice_jugador]
    jugador["carril"] += jugador["teclas"][str(jugada).strip().upper()]
    return jugador["carril"]


def resolver_turno(estado, jugadas):
    """Procesa un turno completo. 'jugadas' puede ser dict {indice: tecla} o lista."""
    validaciones = []
    for indice, jugador in enumerate(estado["jugadores"]):
        if isinstance(jugadas, dict):
            jugada = jugadas.get(indice, "")
        else:
            jugada = jugadas[indice] if indice < len(jugadas) else ""
        validaciones.append(validar_jugada(estado, indice, jugada))

    if any(not valida for valida, _mensaje in validaciones):
        estado["eventos"] = [mensaje for _valida, mensaje in validaciones]
        return estado["eventos"]

    for indice, jugador in enumerate(estado["jugadores"]):
        jugada = jugadas.get(indice) if isinstance(jugadas, dict) else jugadas[indice]
        mover_jugador(estado, indice, jugada)

    estado["obstaculo"] = None
    estado["item"] = None
    eventos = []

    tipo = random.randint(1, 5)
    if tipo == 1:
        obstaculo = random.randint(1, estado["carriles"])
        estado["obstaculo"] = obstaculo
        eventos.append("Obstáculo en carril {}".format(obstaculo))
        for jugador in estado["jugadores"]:
            if jugador["carril"] == obstaculo:
                if jugador["escudo"] > 0:
                    eventos.append("{}: escudo activado".format(jugador["nombre"]))
                else:
                    jugador["puntaje"] -= 600
                    eventos.append("{}: choque (-600 puntos)".format(jugador["nombre"]))
                    if estado["modo"] == "local":
                        estado["terminado"] = True
                        estado["motivo"] = "Game over por choque"
    elif tipo == 2:
        objeto = random.randint(1, 3)
        carril_objeto = random.randint(1, estado["carriles"])
        estado["item"] = "{} en carril {}".format(objeto, carril_objeto)
        eventos.append("Ítem {} en carril {}".format(objeto, carril_objeto))
        for jugador in estado["jugadores"]:
            if jugador["carril"] == carril_objeto:
                if objeto == 1:
                    jugador["puntaje"] += 800
                    jugador["velocidad"] = 10
                    eventos.append("{}: +800 puntos y velocidad".format(jugador["nombre"]))
                elif objeto == 2:
                    jugador["puntaje"] += 500
                    jugador["escudo"] = 8
                    eventos.append("{}: +500 puntos y escudo".format(jugador["nombre"]))
                else:
                    eventos.append("{}: pista despejada".format(jugador["nombre"]))
    else:
        eventos.append("Pista despejada")

    for jugador in estado["jugadores"]:
        if jugador["velocidad"] > 0:
            jugador["velocidad"] -= 1
        if jugador["escudo"] > 0:
            jugador["escudo"] -= 1

    estado["turno"] += 1

    if estado["turno"] % 60 == 0:
        for jugador in estado["jugadores"]:
            jugador["puntaje"] += 1000
        eventos.append("Bonificación: +1000 puntos para todos")

    if estado["turno"] >= estado["max_turnos"]:
        estado["terminado"] = True
        estado["motivo"] = "Se completaron todos los turnos"

    estado["eventos"] = eventos
    return eventos


def resultado(estado):
    """Determina ganador, empate y detalle final."""
    puntajes = [jugador["puntaje"] for jugador in estado["jugadores"]]

    if len(puntajes) == 1:
        gano = estado["turno"] >= estado["max_turnos"] and puntajes[0] >= 0
        if gano:
            detalle = "¡Ganaste! Completaste la carrera con {} puntos.".format(puntajes[0])
        else:
            detalle = "Game over. Puntaje final: {}. Vuelve a intentarlo.".format(puntajes[0])
        return {
            "ganador": 0 if gano else None,
            "empate": False,
            "puntajes": puntajes,
            "detalle": detalle,
        }

    mejor = max(puntajes)
    empatados = [indice for indice, puntos in enumerate(puntajes) if puntos == mejor]
    if len(empatados) > 1:
        return {
            "ganador": None,
            "empate": True,
            "puntajes": puntajes,
            "detalle": "¡Empate! Ambos terminaron con {} puntos.".format(mejor),
        }

    ganador = empatados[0]
    return {
        "ganador": ganador,
        "empate": False,
        "puntajes": puntajes,
        "detalle": "¡Gana {} con {} puntos!".format(
            estado["jugadores"][ganador]["nombre"], mejor
        ),
    }


def resumen_estado(estado):
    """Devuelve un texto listo para mostrar; no imprime nada."""
    lineas = ["Turno {}/{}".format(estado["turno"], estado["max_turnos"])]
    for jugador in estado["jugadores"]:
        lineas.append(
            "{} - carril {} | puntos {} | escudo {} | velocidad {}".format(
                jugador["nombre"],
                jugador["carril"],
                jugador["puntaje"],
                jugador["escudo"],
                jugador["velocidad"],
            )
        )
    lineas.extend(estado["eventos"])
    return "\n".join(lineas)
