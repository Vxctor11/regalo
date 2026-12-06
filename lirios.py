#!/usr/bin/env python3
"""Ramo de lirios de colores dibujado con números en la terminal.

Uso:
    python lirios.py                 # ramo estático
    python lirios.py --animar        # el ramo crece y florece
    python lirios.py --mensaje "para ti"
"""
import argparse
import math
import os
import sys
import time

ANCHO, ALTO = 96, 46
ASPECTO = 2.1  # un carácter de terminal es ~2 veces más alto que ancho

# (color de la garganta, color de la punta del pétalo)
COLORES = {
    "rosa":     ((255, 235, 245), (235, 70, 150)),
    "naranja":  ((255, 225, 150), (240, 100, 25)),
    "blanco":   ((255, 255, 230), (205, 215, 240)),
    "amarillo": ((255, 250, 200), (240, 185, 15)),
    "morado":   ((245, 225, 255), (135, 60, 205)),
    "rojo":     ((255, 210, 170), (205, 25, 45)),
    "coral":    ((255, 230, 210), (250, 110, 95)),
}

# (x, y, radio, color, rotación, manchas)  — de atrás hacia adelante
FLORES = [
    (48, 8, 7.5, "rosa", 0.10, True),
    (29, 12, 6.5, "naranja", 0.40, True),
    (67, 12, 6.5, "morado", -0.30, False),
    (16, 21, 5.5, "amarillo", 0.20, False),
    (80, 21, 5.5, "rojo", 0.05, True),
    (38, 21, 5.8, "blanco", 0.35, False),
    (59, 21, 5.8, "coral", -0.15, True),
]

NUDO = (48, 32)
VERDE_TALLO = (60, 150, 70)
VERDE_HOJA_A = (40, 110, 50)
VERDE_HOJA_B = (130, 210, 110)
LISTON = (250, 205, 70)


def mezclar(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def ruido(x, y, k):
    """Pseudoaleatorio determinista en [0, 1) para cada celda."""
    h = (x * 73856093) ^ (y * 19349663) ^ (k * 83492791)
    h = (h ^ (h >> 13)) * 1274126177
    return ((h ^ (h >> 16)) & 0xFFFF) / 65536


class Lienzo:
    def __init__(self):
        self.celdas = [[None] * ANCHO for _ in range(ALTO)]

    def poner(self, x, y, ch, rgb):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < ANCHO and 0 <= y < ALTO:
            self.celdas[y][x] = (ch, rgb)

    def linea(self, x0, y0, x1, y1, color, fraccion=1.0, semilla=0):
        pasos = int(max(abs(x1 - x0), abs(y1 - y0) * ASPECTO) * 2) + 1
        pendiente = (x1 - x0) / ASPECTO / max(1e-6, (y1 - y0))
        ch = "1" if abs(pendiente) < 0.35 else ("7" if pendiente < 0 else "4")
        for i in range(int(pasos * fraccion) + 1):
            t = i / pasos
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            tono = mezclar(color, VERDE_HOJA_A, ruido(int(x), int(y), semilla) * 0.6)
            self.poner(x, y, ch, tono)

    def texto(self, tiempo=0):
        filas = []
        for y, fila in enumerate(self.celdas):
            partes, ultimo = [], None
            for x, celda in enumerate(fila):
                if celda is None:
                    if ultimo is not None:
                        partes.append("\x1b[0m")
                        ultimo = None
                    partes.append(" ")
                    continue
                ch, rgb = celda
                if tiempo and ch.isdigit() and ruido(x, y, tiempo) < 0.06:
                    ch = str(int(ruido(y, x, tiempo) * 10))  # parpadeo de números
                if rgb != ultimo:
                    partes.append("\x1b[38;2;%d;%d;%dm" % rgb)
                    ultimo = rgb
                partes.append(ch)
            partes.append("\x1b[0m")
            filas.append("".join(partes).rstrip())
        return "\n".join(filas)


def hoja(lz, x0, y0, x1, y1, ancho, escala, k):
    x1 = x0 + (x1 - x0) * escala
    y1 = y0 + (y1 - y0) * escala
    ax, ay = (x1 - x0) / ASPECTO, y1 - y0
    largo = math.hypot(ax, ay)
    if largo < 0.5:
        return
    ux, uy = ax / largo, ay / largo
    for y in range(int(min(y0, y1)) - 3, int(max(y0, y1)) + 4):
        for x in range(int(min(x0, x1)) - 8, int(max(x0, x1)) + 9):
            dx, dy = (x - x0) / ASPECTO, y - y0
            u = (dx * ux + dy * uy) / largo
            d = abs(dx * -uy + dy * ux)
            if 0 <= u <= 1 and d < ancho * escala * math.sin(math.pi * u) ** 0.8:
                rgb = mezclar(VERDE_HOJA_A, VERDE_HOJA_B, u * 0.8 + ruido(x, y, k) * 0.2)
                lz.poner(x, y, str(int(u * 9.99)), rgb)


def flor(lz, cx, cy, R, color, rot, manchas, k):
    if R < 0.6:
        return
    garganta, punta = COLORES[color]
    for y in range(int(cy - R) - 1, int(cy + R) + 2):
        for x in range(int(cx - R * ASPECTO) - 2, int(cx + R * ASPECTO) + 3):
            dx, dy = (x - cx) / ASPECTO, y - cy
            r = math.hypot(dx, dy)
            if r > R:
                continue
            t = r / R
            th = math.atan2(dy, dx) - rot
            # distancia angular al eje del pétalo más cercano (6 pétalos)
            d = abs(((th + math.pi / 6) % (math.pi / 3)) - math.pi / 6)
            lateral = r * math.sin(d)
            media = R * 0.2 * math.sin(math.pi * min(1.0, 0.1 + 0.9 * t)) ** 0.9
            if t >= 0.18 and lateral >= media:
                continue
            if t < 0.12:
                lz.poner(x, y, "0", (185, 225, 110))  # centro verdoso
                continue
            rgb = mezclar(garganta, punta, t ** 0.75)
            if lateral < 0.25 and 0.2 < t < 0.9:     # nervio central
                rgb = mezclar(rgb, (255, 255, 255), 0.3)
            if manchas and 0.22 < t < 0.6 and ruido(x, y, k) < 0.16:
                rgb = tuple(int(c * 0.45) for c in punta)
                lz.poner(x, y, "8", rgb)
                continue
            lz.poner(x, y, str(min(9, int(t * 10))), rgb)
    # estambres
    for i in range(6):
        a = rot + i * math.pi / 3 + math.pi / 6  # entre pétalos
        largo = 0.42 * R
        if R > 4:
            rr = 0.25 * R
            lz.poner(cx + math.cos(a) * rr * ASPECTO, cy + math.sin(a) * rr, "1", (215, 240, 170))
        lz.poner(cx + math.cos(a) * largo * ASPECTO, cy + math.sin(a) * largo, "9", (165, 65, 20))


def liston(lz, cx, cy):
    oscuro = mezclar(LISTON, (120, 70, 0), 0.45)
    for lado in (-1, 1):
        for dy in range(-2, 3):
            ancho = 7 - abs(dy) * 2
            for dx in range(1, ancho + 1):
                borde = dx == ancho or abs(dy) == 2
                lz.poner(cx + lado * (dx + 1), cy + dy, "0", oscuro if borde else LISTON)
        for j in range(5):  # colas
            lz.poner(cx + lado * (2 + j), cy + 2 + j, "7" if lado < 0 else "4", oscuro)
            lz.poner(cx + lado * (3 + j), cy + 2 + j, "7" if lado < 0 else "4", LISTON)
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            lz.poner(cx + dx, cy + dy, "8", oscuro)


def dibujar(progreso=1.0, mensaje=""):
    lz = Lienzo()
    nx, ny = NUDO
    tallo = min(1.0, progreso / 0.45)
    brote = max(0.0, (progreso - 0.35) / 0.65)
    brote = 1 - (1 - brote) ** 3  # suavizado

    # tallos bajo el nudo
    for i, desplaz in enumerate((-6, -4, -2, 0, 2, 4, 6)):
        lz.linea(nx + desplaz // 3, ny, nx + desplaz, ALTO - 4, VERDE_TALLO, 1.0, i)
    # tallos hacia cada flor (crecen desde el nudo)
    for i, (x, y, *_r) in enumerate(FLORES):
        lz.linea(nx, ny, x, y, VERDE_TALLO, tallo, 10 + i)
    # hojas
    for i, (x1, y1, w) in enumerate([(22, 26, 1.5), (74, 26, 1.5)]):
        hoja(lz, nx, ny, x1, y1, w, tallo, 20 + i)
    # flores
    for i, (x, y, R, color, rot, manchas) in enumerate(FLORES):
        flor(lz, x, y, R * brote, color, rot + (1 - brote) * 1.2, manchas, 30 + i)
    liston(lz, nx, ny)

    if mensaje and progreso >= 1.0:
        x0 = nx - len(mensaje) // 2
        for j, ch in enumerate(mensaje):
            lz.poner(x0 + j, ALTO - 2, ch, mezclar((255, 120, 180), (180, 120, 255), j / max(1, len(mensaje))))
    return lz


def main():
    p = argparse.ArgumentParser(description="Ramo de lirios de colores hecho de números.")
    p.add_argument("--animar", action="store_true", help="hacer crecer el ramo")
    p.add_argument("--mensaje", default="", help="texto debajo del ramo")
    p.add_argument("--fps", type=float, default=20)
    args = p.parse_args()

    if os.name == "nt":
        os.system("")  # activa los códigos ANSI en la consola de Windows

    if not args.animar:
        print(dibujar(1.0, args.mensaje).texto())
        return

    sys.stdout.write("\x1b[2J\x1b[?25l")
    try:
        cuadros = 60
        for f in range(cuadros + 1):
            sys.stdout.write("\x1b[H" + dibujar(f / cuadros, args.mensaje).texto() + "\n")
            sys.stdout.flush()
            time.sleep(1 / args.fps)
        final = dibujar(1.0, args.mensaje)
        for t in range(1, 10**9):  # los números siguen parpadeando
            sys.stdout.write("\x1b[H" + final.texto(t) + "\n")
            sys.stdout.flush()
            time.sleep(1 / args.fps)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\x1b[0m\x1b[?25h\n")


if __name__ == "__main__":
    main()
