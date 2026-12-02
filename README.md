# NEON RACE

Proyecto integrador de **Lógica de Programación · UIDE** — Fase 4: Desarrollo.

## 1. El juego

NEON RACE es una carrera simulada por turnos. Hay dos formas de jugar:

- **Modo local:** una pista de 2 carriles para un jugador. Se mueve con `A` (izquierda) y `D` (derecha). Cada turno puede aparecer un obstáculo o un ítem (velocidad, escudo o pista despejada). Si choca sin escudo termina la partida; si completa los 60 turnos, gana.
- **Modo multijugador:** una pista de 4 carriles. El **Jugador 1** es el anfitrión y corre en `server.py` con `A`/`D`; el **Jugador 2** corre en `client.py` con `J`/`L`. El servidor recibe la jugada del cliente, procesa **toda** la lógica con `game_logic.py` y devuelve el estado actualizado. Gana quien tenga más puntos al terminar los 120 turnos; si empatan, se declara el empate.

Las jugadas se validan antes de aplicarse: formato de tecla y límite de carriles. Una jugada inválida no consume turno.

## 2. Estructura del proyecto

```text
ProyectoJuego/
├── juego.py        # menú y partida local (punto de entrada)
├── game_logic.py   # lógica pura, sin input ni print
├── server.py       # servidor UDP, Jugador 1
├── client.py       # cliente UDP, Jugador 2
├── diseno/         # diagramas .rap de la Fase 2
├── LICENSE
└── README.md
```

## 3. Integrantes

| Integrante | Rol | Aporte principal |
| --- | --- | --- |
| [Michael Cadena] | Análisis y requisitos | Definición de requisitos funcionales (RF-10, fin de partida, puntajes). |
| [Agustin Jara] | Diseño | Diagrama de la Fase 2 y flujo de los modos de juego. |
| [Jácome Falconí David] | Implementación y pruebas | Código de `game_logic.py`, `juego.py`, `server.py` y `client.py`; validaciones. |

## 4. Cómo ejecutarlo

No se necesitan paquetes adicionales, solo Python 3.

### Modo local

```bash
python juego.py
```

1. Responder `1` si la computadora cumple los requisitos mínimos (`2` sale del programa).
2. Elegir `1` para **Modo local**.
3. Escribir `A` o `D` en cada turno. Una entrada inválida muestra el error y vuelve a pedir la jugada.
4. Al terminar se muestra el puntaje final y el resultado (victoria o *game over*).
5. Elegir `3` en el menú para salir.

### Modo multijugador (sockets UDP)

Abrir dos terminales en la carpeta del proyecto:

```bash
# Terminal 1 (anfitrión / Jugador 1)
python server.py

# Terminal 2 (Jugador 2)
python client.py
```

El servidor debe iniciarse primero. Por defecto usa `127.0.0.1:9999`; se puede cambiar con las variables `NEON_HOST` y `NEON_PORT`.

| Modo | Jugador | Teclas |
| --- | --- | --- |
| Local | Jugador 1 | `A` / `D` |
| Multijugador | Jugador 1 (servidor) | `A` / `D` |
| Multijugador | Jugador 2 (cliente) | `J` / `L` |

## 5. Organización del código

| Archivo | Responsabilidad |
| --- | --- |
| `game_logic.py` | Lógica pura: crear el estado, validar jugadas, mover, resolver turnos, determinar ganador y empate. **No tiene `input()` ni `print()`.** |
| `juego.py` | Menú e interacción del modo local. Importa `game_logic`. |
| `server.py` | Crea el socket UDP, espera al cliente, recibe la jugada del Jugador 2, pide la del Jugador 1, llama a `game_logic` y envía el resultado. |
| `client.py` | Conecta con el servidor, envía la jugada del Jugador 2 y muestra el estado recibido. |
| `diseno/` | Diagramas `.rap` de la Fase 2 (DF1, DF2 y DF3). |

El estado de la partida se guarda en un **diccionario** que contiene una **lista de jugadores**; cada jugador es otro diccionario con carril, puntaje, escudo, velocidad y sus teclas. El mismo código (un solo `for` sobre la lista de jugadores) atiende a los dos jugadores, sin repetir bloques.

## 6. Funciones de game_logic.py

| Función | Archivo | Recibe | Devuelve | Diagrama de la Fase 2 |
| --- | --- | --- | --- | --- |
| `crear_estado` | `game_logic.py` | `cantidad_jugadores`, `carriles`, `max_turnos` | Diccionario con turno, jugadores y configuración | Inicio y estado inicial del juego |
| `validar_jugada` | `game_logic.py` | `estado`, `indice_jugador`, `jugada` | `(booleano, mensaje)` | Validación de teclas y RF-10 (no salirse de la pista) |
| `mover_jugador` | `game_logic.py` | `estado`, `indice_jugador`, `jugada` | Nuevo carril | Movimiento del jugador (función única para ambos) |
| `resolver_turno` | `game_logic.py` | `estado`, `jugadas` | Lista de eventos | Obstáculos, ítems, duración de habilidades y bonificación |
| `resultado` | `game_logic.py` | `estado` | Diccionario con `ganador`, `empate`, `puntajes` y `detalle` | Fin de partida y determinación del ganador |
| `resumen_estado` | `game_logic.py` | `estado` | Texto listo para mostrar | Visualización del estado en consola |

`server.py` y `juego.py` importan estas mismas funciones: la lógica no se duplica en la interfaz ni en la red.

## 7. Cambios desde la Fase 3

- Se eliminaron `menu.py`, `local.py`, `multijugador.py` y `Neon_race2.py`; su lógica quedó concentrada en `game_logic.py` y su interfaz en `juego.py`.
- El estado pasó de variables sueltas a un **diccionario con una lista de jugadores**.
- La validación de jugadas se unificó en `validar_jugada`, usada por el modo local, el servidor y el cliente.
- `resolver_turno` centraliza obstáculos, ítems, escudos, bonificaciones y fin de partida; `resultado` decide ganador o empate.
- `client.py` y `server.py` pasaron de ser descripciones en comentarios a implementaciones UDP funcionales que reutilizan `game_logic.py`.
- `juego.py` es ahora el punto de entrada indicado en las instrucciones (`python juego.py`).
- `server.py` y `client.py` quedaron en la raíz del proyecto, junto a `juego.py` y `game_logic.py`, como pide la estructura de la Fase 4.
- Se agregó la carpeta `diseno/` con los diagramas de la Fase 2 (`DF1.rap`, `DF2_validacion.json` y `DF3.rap.rap`).

## 8. Video de avance

Enlace al video (máximo 5 minutos): https://drive.google.com/file/d/1Ou8gRZFXeYNb16KYJG_q_IyeHY7Vzfq8/view?usp=sharing

El video muestra una partida local completa, una jugada inválida y la explicación de dos funciones de `game_logic.py` (`validar_jugada` y `resolver_turno`). Participan todos los integrantes.

## 9. Créditos y uso de IA

- **Código de terceros:** no se utilizó código externo; los módulos fueron escritos para este proyecto.
- **Librerías:** Python 3 y los módulos estándar `random`, `socket` y `json` (sin instalación adicional).
- **Recursos visuales:** ninguno; la interfaz es únicamente de texto en consola.
- **Referencias:** documento *Fase 1 – Análisis y Requisitos de NEON RACE*, diagrama de la Fase 2 e instrucciones de la Fase 4.
- **Uso de IA:** se utilizaron asistentes de IA (**Claude** y **OpenCode**) como apoyo durante el desarrollo. **Para el código de la lógica:** ayudaron a depurar errores, revisar las validaciones y entender cómo pasar las variables de los diagramas al código. El equipo revisó y probó todo el código entregado.

## 10. Licencia

Este proyecto se distribuye bajo la licencia **MIT**. Consulta el archivo [`LICENSE`](LICENSE) para ver el texto completo.
