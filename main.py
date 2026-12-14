import os

# Translate a maze row-block into a binary string: open cells become 1,
# walls (including the separator between rows) become 0.
_TABLE = bytes.maketrans(b".#SE", b"1011")


def solve_bits(raw, width):
    """Bidirectional BFS where each frontier is one big integer.

    Bit i of a frontier marks a cell; shifting the integer by 1 or by
    the row width moves every frontier cell to a neighbour at once, so
    a whole BFS level is a handful of C-level bigint operations.  The
    separator wall at the end of each row stops left/right shifts from
    wrapping into the next row.  Levels alternate between the start
    side and the exit side, so when a fresh frontier first touches
    cells the other side has already reached, the meeting depth is
    known exactly from the level counter alone.
    """
    open_mask = int(raw.translate(_TABLE), 2)
    last = len(raw) - 1
    front_a = 1 << (last - raw.find(b"S"))
    front_b = 1 << (last - raw.find(b"E"))
    seen_a = front_a
    seen_b = front_b
    depth = 0
    while True:
        front_a = (
            (front_a << 1) | (front_a >> 1)
            | (front_a << width) | (front_a >> width)
        ) & open_mask & ~seen_a
        if front_a & seen_b:
            return 2 * depth + 1
        if not front_a:
            return -1
        seen_a |= front_a
        front_b = (
            (front_b << 1) | (front_b >> 1)
            | (front_b << width) | (front_b >> width)
        ) & open_mask & ~seen_b
        if front_b & seen_a:
            return 2 * depth + 2
        if not front_b:
            return -1
        seen_b |= front_b
        depth += 1


def solve_cells(raw, width):
    """Bidirectional BFS over a flat bytearray, one cell at a time.

    The grid is padded with a wall row above and below and a wall
    separator after every row, so neighbour indices never need bounds
    checks.  Visited cells are overwritten in place: 1 for the start
    side, 2 for the exit side, leaving '.' (46) as the only byte an
    unvisited open cell can hold.  This wins on corridor mazes, where
    the path is thousands of levels long but each frontier is tiny.
    """
    grid = bytearray(b"#" * width + raw + b"#" * (width + 1))
    start = grid.find(83)
    exit_ = grid.find(69)
    grid[start] = 1
    grid[exit_] = 2
    front_a = [start]
    front_b = [exit_]
    depth = 0
    while front_a and front_b:
        nxt = []
        append = nxt.append
        for u in front_a:
            v = u - 1
            c = grid[v]
            if c == 46:
                grid[v] = 1
                append(v)
            elif c == 2:
                return 2 * depth + 1
            v = u + 1
            c = grid[v]
            if c == 46:
                grid[v] = 1
                append(v)
            elif c == 2:
                return 2 * depth + 1
            v = u - width
            c = grid[v]
            if c == 46:
                grid[v] = 1
                append(v)
            elif c == 2:
                return 2 * depth + 1
            v = u + width
            c = grid[v]
            if c == 46:
                grid[v] = 1
                append(v)
            elif c == 2:
                return 2 * depth + 1
        front_a = nxt
        if not front_a:
            return -1
        nxt = []
        append = nxt.append
        for u in front_b:
            v = u - 1
            c = grid[v]
            if c == 46:
                grid[v] = 2
                append(v)
            elif c == 1:
                return 2 * depth + 2
            v = u + 1
            c = grid[v]
            if c == 46:
                grid[v] = 2
                append(v)
            elif c == 1:
                return 2 * depth + 2
            v = u - width
            c = grid[v]
            if c == 46:
                grid[v] = 2
                append(v)
            elif c == 1:
                return 2 * depth + 2
            v = u + width
            c = grid[v]
            if c == 46:
                grid[v] = 2
                append(v)
            elif c == 1:
                return 2 * depth + 2
        front_b = nxt
        depth += 1
    return -1


def main():
    name = ""
    for entry in os.listdir("/input"):
        if entry.endswith(".in"):
            name = entry
            break
    with open("/input/" + name, "rb") as handle:
        tokens = handle.read().split()
    total = int(tokens[0])
    pos = 1
    answers = []
    append = answers.append
    for _ in range(total):
        rows = int(tokens[pos])
        cols = int(tokens[pos + 1])
        pos += 2
        raw = b"#".join(tokens[pos:pos + rows])
        pos += rows
        cells = rows * cols
        # Benchmarks: the bigint frontier wins down to a few hundred
        # cells and up to about 46% walls (looped mazes included);
        # denser mazes are the long-corridor kinds (serpentines,
        # spirals, perfect mazes, nested rings, all near 50% walls),
        # where thousands of tiny levels suit the cell frontier.
        if cells >= 400 and raw.count(35) * 50 < cells * 23:
            append(solve_bits(raw, cols + 1))
        else:
            append(solve_cells(raw, cols + 1))
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + name[:-3] + ".out", "w") as handle:
        handle.write("\n".join(map(str, answers)) + "\n")


main()
