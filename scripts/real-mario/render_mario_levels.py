"""Decode the generated .NET Mario.exe map data without running the game."""

from pathlib import Path
import sys
import dnfile

PE = dnfile.dnPE('/tmp/solved-check/Mario.exe')
RVAS = [entry.Rva for entry in PE.net.mdtables.FieldRva.rows]
LENGTHS = [130, 133, 216, 111, 120, 142, 164, 126,
           124, 133, 216, 111, 120, 142, 164, 126,
           124, 133, 198, 111, 120, 142, 164, 126,
           124, 133, 198, 111, 120, 142, 164, 126,
           124, 133, 198, 111, 120, 142, 164, 126]
DOS_CHAR = {1: 'G', 2: 'B', 3: '?', 4: 'U', 6: 'S', 7: 'O', 8: 'F', 9: 'C', 11: 'M'}


def map_data(index):
    raw = PE.get_data(RVAS[10 + index], LENGTHS[index])
    return bytes(value ^ 0x18 ^ ((index * 55 + i * 29) & 255)
                 for i, value in enumerate(raw))


def render(index):
    data = map_data(index)
    grid = [['.' for _ in range(145)] for _ in range(15)]
    def put(x, y, c):
        if 0 <= x < 145 and 0 <= y < 15:
            grid[y][x] = c
    pos = 0
    events = []
    while pos < len(data):
        opcode = data[pos]
        pos += 1
        if opcode == 255:
            break
        if opcode == 1:
            tile, x1, y1, x2, y2 = data[pos:pos + 5]
            pos += 5
            c = DOS_CHAR.get(tile, '.')
            events.append(('rect', c, x1, y1 - 7, x2, y2 - 7))
            for y in range(y1 - 7, y2 - 6):
                for x in range(x1, x2 + 1):
                    put(x, y, c)
        elif opcode == 2:
            x, height = data[pos:pos + 2]
            pos += 2
            y = 13 - height
            events.append(('pipe', x, height))
            put(x, y, '[')
            put(x + 1, y, ']')
            for yy in range(y + 1, 13):
                put(x, yy, '|')
                put(x + 1, yy, '|')
        elif opcode in (3, 4):
            x, height = data[pos:pos + 2]
            pos += 2
            events.append(('stairs_up' if opcode == 3 else 'stairs_down', x, height))
            for dx in range(height):
                rows = range(dx + 1) if opcode == 3 else range(height - dx)
                for dy in rows:
                    put(x + dx, 12 - dy, '#')
        elif opcode == 5:
            tile, x, y = data[pos:pos + 3]
            pos += 3
            c = DOS_CHAR.get(tile, '.')
            events.append(('point', c, x, y - 7))
            put(x, y - 7, c)
        else:
            raise ValueError((index, pos, opcode))
    print('LEVEL', index + 1, 'bytes', len(data), 'events', len(events))
    for start in range(0, 145, 73):
        end = min(start + 73, 145)
        print('columns', start, 'to', end - 1)
        for y, row in enumerate(grid):
            print(f'{y:02d}', ''.join(row[start:end]))
    print('events', events)
    return events


if __name__ == '__main__':
    render(int(sys.argv[1]) - 1 if len(sys.argv) > 1 else 23)
