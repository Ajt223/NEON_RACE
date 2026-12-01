"""Cliente UDP de NEON RACE (Fase 4).

El Jugador 2 se conecta al servidor, envía su jugada y muestra el estado de
la partida que le devuelve el servidor. Usa game_logic.py para validar.
"""

import json
import os
import socket
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import game_logic

HOST = os.environ.get("NEON_HOST", "127.0.0.1")
PORT = int(os.environ.get("NEON_PORT", "9999"))


def main():
    socket_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    socket_udp.settimeout(30)
    servidor = (HOST, PORT)
    socket_udp.sendto(json.dumps({"tipo": "hola", "nombre": "Jugador 2"}).encode("utf-8"), servidor)

    datos, _servidor = socket_udp.recvfrom(4096)
    mensaje = json.loads(datos.decode("utf-8"))
    estado = mensaje["estado"]
    print("Conectado al servidor. Eres el Jugador 2.")

    while True:
        print("\n" + game_logic.resumen_estado(estado))
        jugada = input("Jugador 2 (J = izquierda / L = derecha): ").strip()

        valida, aviso = game_logic.validar_jugada(estado, 1, jugada)
        if not valida:
            print(aviso)
            continue

        socket_udp.sendto(json.dumps({"tipo": "jugada", "jugada": jugada}).encode("utf-8"), servidor)

        datos, _servidor = socket_udp.recvfrom(4096)
        mensaje = json.loads(datos.decode("utf-8"))

        if mensaje["tipo"] == "error":
            print("El servidor rechazó la jugada: " + mensaje["mensaje"])
            estado = mensaje["estado"]
            continue

        estado = mensaje["estado"]
        print("\n" + game_logic.resumen_estado(estado))
        print("Eventos: " + " | ".join(mensaje["eventos"]))

        if mensaje["tipo"] == "fin":
            print("\n===== RESULTADO FINAL =====")
            print(mensaje["resultado"]["detalle"])
            break

    socket_udp.close()


if __name__ == "__main__":
    main()
