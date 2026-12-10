"""64-Maze Blitz: fastest exact shortest-path solver for batches of grid mazes.

Reads a batch of mazes and writes one line per maze: the minimum number of
4-directional steps from 'S' to 'E', or -1 if unreachable.

Input (per the brief): line 1 is T (1..64); each maze starts with 'R C'
(2 <= R, C <= 120) followed by R lines of C characters ('.' open, '#' wall,
'S' start, 'E' exit).

Grading runs this program as `python3 -P -s main.py` with no arguments: it
reads the batch from /input/<id>.in (the only file in /input) and writes the
answers to /output/<id>.out. When /input holds no .in file (the public sample
check), it reads stdin and writes stdout instead.

Method: bidirectional bitset BFS. Each row of the maze is one Python int used
as a bitmask of its open cells, so a whole frontier row expands in a few
C-level big-int operations instead of one Python step per cell. Only rows
holding frontier cells are processed each layer, and the search grows from
both 'S' and 'E', expanding the narrower side first, so long one-cell
corridors cost about half the layers of a one-way search. A maze with no
walls at all is answered directly with the Manhattan distance. Standard
library only, no dependencies.
"""

import os
import sys

_TR = bytes.maketrans(b".SE#", b"1110")
_T01 = bytes.maketrans(b".SE#", b"\x01\x01\x01\x00")


def solve_batch(data):
    """Solve all mazes in `data` (bytes); return a list of answer strings."""
    toks = data.split()
    if not toks:
        return []
    t = int(toks[0])
    pos = 1
    out = []
    for _ in range(t):
        r_count = int(toks[pos])
        c_count = int(toks[pos + 1])
        pos += 2
        rows = toks[pos:pos + r_count]
        pos += r_count

        # Row bitmasks of open cells (bit C-1-c is column c) and S/E spots,
        # stored at index r+1 so rows 0 and R+1 are zero padding.
        open_m = [0] * (r_count + 2)
        s_row = s_col = e_row = e_col = -1
        has_wall = False
        for r in range(r_count):
            row = rows[r]
            j = row.find(b"S")
            if j >= 0:
                s_row, s_col = r, j
            j = row.find(b"E")
            if j >= 0:
                e_row, e_col = r, j
            if not has_wall and row.find(b"#") >= 0:
                has_wall = True
            open_m[r + 1] = int(row.translate(_TR), 2)

        if not has_wall:
            # No walls: the shortest path is the Manhattan distance.
            out.append(str(abs(s_row - e_row) + abs(s_col - e_col)))
            continue

        # Bidirectional bitset BFS on rows padded with a zero row top/bottom,
        # so neighbours never need a bounds check. Each layer expands the
        # side whose active row band is narrower (ties alternate), which
        # halves the layers on long corridors and keeps pocket cases cheap.
        sr = s_row + 1
        er = e_row + 1
        n = r_count + 2
        s_bit = 1 << (c_count - 1 - s_col)
        e_bit = 1 << (c_count - 1 - e_col)
        vis_f = [0] * n
        vis_b = [0] * n
        front_f = [0] * n
        front_b = [0] * n
        nxt = [0] * n
        vis_f[sr] = front_f[sr] = s_bit
        vis_b[er] = front_b[er] = e_bit
        lo_f = hi_f = sr
        lo_b = hi_b = er
        dist_f = dist_b = 0
        ans = -1
        toggle = False
        switched = False
        while True:
            span_f = hi_f - lo_f
            span_b = hi_b - lo_b
            if span_f < span_b:
                side = 0
            elif span_b < span_f:
                side = 1
            else:
                side = 0 if toggle else 1
                toggle = not toggle
            if side == 0:
                front = front_f
                vis = vis_f
                ovis = vis_b
                lo = lo_f
                hi = hi_f
                dist_f += 1
            else:
                front = front_b
                vis = vis_b
                ovis = vis_f
                lo = lo_b
                hi = hi_b
                dist_b += 1
            rlo = lo - 1 if lo > 1 else 1
            rhi = hi + 1 if hi < r_count else r_count
            touched = []
            met = False
            for r in range(rlo, rhi + 1):
                f = front[r]
                c = ((f | (f >> 1) | (f << 1)) | front[r - 1] | front[r + 1]) & open_m[r] & ~vis[r]
                nxt[r] = c
                if c:
                    if c & ovis[r]:
                        met = True
                        break
                    touched.append(r)
            if met:
                ans = dist_f + dist_b
                break
            if not touched:
                break
            front[rlo:rhi + 1] = nxt[rlo:rhi + 1]
            front[rlo - 1] = 0
            front[rhi + 1] = 0
            for r in touched:
                vis[r] |= nxt[r]
            if side == 0:
                lo_f = touched[0]
                hi_f = touched[-1]
            else:
                lo_b = touched[0]
                hi_b = touched[-1]
            # A search that has run hundreds of layers with only a few
            # frontier cells is walking a corridor: finish it with a plain
            # deque BFS, which visits each cell once instead of paying a
            # whole bitset layer per step.
            if (dist_f + dist_b) & 63 == 0:
                pop = 0
                for r in range(lo_f, hi_f + 1):
                    pop += front_f[r].bit_count()
                    if pop > 16:
                        break
                if pop <= 16:
                    switched = True
                    break
        if switched:
            # Narrow-frontier corridor: finish with a flat-index BFS from
            # the forward frontier (all its cells are dist_f steps from S).
            # The padded flat grid needs no bounds checks: padding cells
            # are closed, so a step off the edge is never open.
            w = c_count + 2
            open_flat = bytearray((r_count + 2) * w)
            for r in range(r_count):
                open_flat[(r + 1) * w + 1:(r + 1) * w + 1 + c_count] = rows[r].translate(_T01)
            dist = [-1] * ((r_count + 2) * w)
            for r in range(1, r_count + 1):
                bits = vis_f[r]
                while bits:
                    lb = bits & -bits
                    dist[r * w + (c_count - lb.bit_length()) + 1] = -2
                    bits ^= lb
            q = []
            for r in range(lo_f, hi_f + 1):
                bits = front_f[r]
                while bits:
                    lb = bits & -bits
                    idx = r * w + (c_count - lb.bit_length()) + 1
                    dist[idx] = dist_f
                    q.append(idx)
                    bits ^= lb
            e_idx = er * w + e_col + 1
            of = open_flat
            dd = dist
            q_append = q.append
            head = 0
            while head < len(q):
                idx = q[head]
                head += 1
                d = dd[idx]
                if idx == e_idx:
                    ans = d
                    break
                nd = d + 1
                nidx = idx - 1
                if of[nidx] and dd[nidx] == -1:
                    dd[nidx] = nd
                    q_append(nidx)
                nidx = idx + 1
                if of[nidx] and dd[nidx] == -1:
                    dd[nidx] = nd
                    q_append(nidx)
                nidx = idx - w
                if of[nidx] and dd[nidx] == -1:
                    dd[nidx] = nd
                    q_append(nidx)
                nidx = idx + w
                if of[nidx] and dd[nidx] == -1:
                    dd[nidx] = nd
                    q_append(nidx)
        out.append(str(ans))
    return out


def main():
    in_path = None
    out_path = None
    if os.path.isdir("/input"):
        names = sorted(n for n in os.listdir("/input") if n.endswith(".in"))
        if names:
            in_path = "/input/" + names[0]
            os.makedirs("/output", exist_ok=True)
            out_path = "/output/" + names[0][:-3] + ".out"
    if in_path is not None:
        with open(in_path, "rb") as fh:
            data = fh.read()
    else:
        data = sys.stdin.buffer.read()
    answers = solve_batch(data)
    text = "\n".join(answers)
    if answers:
        text += "\n"
    if out_path is not None:
        with open(out_path, "w") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
