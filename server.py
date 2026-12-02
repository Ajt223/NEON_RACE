"""Servidor UDP de NEON RACE (Fase 4).

El Jugador 1 actúa como anfitrión: recibe la jugada del cliente, usa las
funciones de game_logic.py para procesarla y devuelve el estado actualizado.
La lógica NO se repite aquí.
"""

import json
import os
import socket

import game_logic

HOST = os.environ.get("NEON_HOST", "0.0.0.0")
PORT = int(os.environ.get("NEON_PORT", "9999"))


def enviar(socket_udp, destino, payload):
    socket_udp.sendto(json.dumps(payload).encode("utf-8"), destino)


def pedir_jugada_anfitrion(estado):
    """Interacción del Jugador 1 en la terminal del servidor."""
    while True:
        jugada = input("Jugador 1 (A / D): ").strip()
        valida, mensaje = game_logic.validar_jugada(estado, 0, jugada)
        if valida:
            return jugada
        print(mensaje)


def main():
    socket_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    socket_udp.bind((HOST, PORT))
    socket_udp.settimeout(30)
    estado = game_logic.crear_estado(cantidad_jugadores=2, carriles=4, max_turnos=120)

    print("Servidor NEON RACE en {}:{} esperando al Jugador 2...".format(HOST, PORT))
    datos, cliente = socket_udp.recvfrom(4096)
    print("Jugador 2 conectado desde {}".format(cliente))
    enviar(socket_udp, cliente, {"tipo": "inicio", "estado": estado})

    while not estado["terminado"]:
        jugada_uno = pedir_jugada_anfitrion(estado)

        while True:
            try:
                datos, cliente = socket_udp.recvfrom(4096)
                mensaje = json.loads(datos.decode("utf-8"))
                if not isinstance(mensaje, dict):
                    enviar(socket_udp, cliente, {"tipo": "error", "mensaje": "Mensaje no válido.", "estado": estado})
                    continue
                jugada_dos = mensaje.get("jugada", "")
                valida, aviso = game_logic.validar_jugada(estado, 1, jugada_dos)
                if valida:
                    break
                enviar(socket_udp, cliente, {"tipo": "error", "mensaje": aviso, "estado": estado})
            except socket.timeout:
                print("Esperando la jugada del cliente...")
            except (ValueError, json.JSONDecodeError):
                enviar(socket_udp, cliente, {"tipo": "error", "mensaje": "Mensaje no válido.", "estado": estado})

        eventos = game_logic.resolver_turno(estado, {0: jugada_uno, 1: jugada_dos})
        print("\n" + game_logic.resumen_estado(estado))
        print("Eventos: " + " | ".join(eventos))

        payload = {"tipo": "fin" if estado["terminado"] else "estado",
                   "estado": estado, "eventos": eventos}
        if estado["terminado"]:
            payload["resultado"] = game_logic.resultado(estado)
        enviar(socket_udp, cliente, payload)

    print("\n===== RESULTADO FINAL =====")
    print(game_logic.resultado(estado)["detalle"])
    socket_udp.close()


if __name__ == "__main__":
    main()
