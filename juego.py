"""Menú y partida local de NEON RACE.

Toda la lógica (validación, turnos, puntajes y ganador) está en game_logic.py.
Este archivo solo se encarga de pedir datos y mostrar mensajes.
"""

import game_logic


def pedir_requisitos():
    while True:
        respuesta = input("¿Tu computadora cumple los requisitos mínimos? (1. Sí / 2. No): ").strip()
        if respuesta == "1":
            print("¡Requisitos cumplidos!")
            return True
        if respuesta == "2":
            print("No cumples los requisitos mínimos. ¡Hasta pronto!")
            return False
        print("Opción inválida. Escribe 1 o 2.")


def jugar_local():
    estado = game_logic.crear_estado(cantidad_jugadores=1, carriles=2, max_turnos=60)
    print("\n===== MODO LOCAL =====")

    while not estado["terminado"]:
        print()
        print(game_logic.resumen_estado(estado))
        jugada = input("Jugador 1 (A = izquierda / D = derecha): ")

        valida, mensaje = game_logic.validar_jugada(estado, 0, jugada)
        if not valida:
            print(mensaje)
            continue

        game_logic.resolver_turno(estado, {0: jugada})

    print()
    print(game_logic.resumen_estado(estado))
    print(game_logic.resultado(estado)["detalle"])
    input("\nPresiona Enter para volver al menú...")


def menu():
    if not pedir_requisitos():
        return

    while True:
        print("\n===== NEON RACE =====")
        print("1. Modo local")
        print("2. Modo multijugador (servidor / cliente)")
        print("3. Salir")
        opcion = input("Selecciona una opción: ").strip()

        if opcion == "1":
            jugar_local()
        elif opcion == "2":
            print("\nPara jugar en red, abre dos terminales:")
            print("  Terminal 1: python server/server.py")
            print("  Terminal 2: python cliente/client.py")
            print("El Jugador 1 es el anfitrión (servidor) y el Jugador 2 es el cliente.")
        elif opcion == "3":
            print("Gracias por jugar NEON RACE. ¡Hasta pronto!")
            break
        else:
            print("Opción inválida. Selecciona 1, 2 o 3.")


if __name__ == "__main__":
    menu()
