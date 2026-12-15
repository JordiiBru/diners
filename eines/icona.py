"""Icones de l'app: el mateix cercle verd del favicon (#4ade80), sobre fons blanc
perquè l'iPhone no admet transparència (la pintaria de negre).
Només biblioteca estàndard: es dibuixa píxel a píxel amb antialiàsing i es desa en PNG.

Ús: python3 eines/icona.py icons"""
import math, struct, sys, zlib
BG = (255, 255, 255)
GREEN = (0x4a, 0xde, 0x80)


def png(path, n):
    cx = cy = n / 2
    r = n * 0.40
    rows = []
    for y in range(n):
        row = bytearray([0])
        for x in range(n):
            # cobertura del cercle en aquest píxel (vora suau d'un píxel)
            a = max(0.0, min(1.0, r - math.hypot(x + .5 - cx, y + .5 - cy) + .5))
            row += bytes(round(BG[i] * (1 - a) + GREEN[i] * a) for i in range(3))
        rows.append(bytes(row))

    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)

    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', n, n, 8, 2, 0, 0, 0))
                + chunk(b'IDAT', zlib.compress(b''.join(rows), 9)) + chunk(b'IEND', b''))


for name, n in [('apple-touch-icon.png', 180), ('icon-192.png', 192), ('icon-512.png', 512)]:
    png(f'{sys.argv[1]}/{name}', n)
    print(name, n)
