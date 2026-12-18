"""Frogger: plan a safe route across traffic and a river."""
from collections import deque
from dataclasses import dataclass, field

WIDTH = 24
# lane: (kind, direction, speed, period, size)  kind: road/river/safe
LANES = [
    ("safe", 0, 0, 1, 0),
    ("river", 1, 1, 7, 4),
    ("river", -1, 1, 9, 5),
    ("safe", 0, 0, 1, 0),
    ("road", -1, 1, 8, 3),
    ("road", 1, 2, 11, 2),
    ("road", -1, 1, 6, 3),
    ("safe", 0, 0, 1, 0),
]
START = (WIDTH // 2, len(LANES) - 1)

def occupied(lane_idx, x, t):
    kind, direction, speed, period, size = LANES[lane_idx]
    if kind == "safe":
        return False
    offset = (direction * speed * t) % period
    return ((x - offset) % period) < size

def is_safe(x, y, t):
    if not (0 <= x < WIDTH and 0 <= y < len(LANES)):
        return False
    kind = LANES[y][0]
    if kind == "road":
        return not occupied(y, x, t)
    if kind == "river":
        return occupied(y, x, t)  # must stand on a log
    return True

def drift(x, y, t):
    """Logs carry the frog sideways."""
    kind, direction, speed, _, _ = LANES[y]
    return x + direction * speed if kind == "river" else x

def find_path(max_time=300):
    """BFS over (x, y, t) states until the far bank is reached."""
    start = (START[0], START[1], 0)
    queue = deque([start])
    parent = {start: None}
    while queue:
        x, y, t = queue.popleft()
        if y == 0:
            path = []
            node = (x, y, t)
            while node:
                path.append(node); node = parent[node]
            return list(reversed(path))
        if t >= max_time:
            continue
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1), (0, 0)):
            nx, ny, nt = x + dx, y + dy, t + 1
            nx = drift(nx, ny, nt) if 0 <= ny < len(LANES) else nx
            state = (nx, ny, nt)
            if state not in parent and is_safe(nx, ny, nt):
                parent[state] = (x, y, t)
                queue.append(state)
    return None

def render(x, y, t):
    rows = []
    for lane_idx, (kind, *_rest) in enumerate(LANES):
        row = []
        for cx in range(WIDTH):
            if (cx, lane_idx) == (x, y):
                row.append("@")
            elif kind == "road":
                row.append("X" if occupied(lane_idx, cx, t) else ".")
            elif kind == "river":
                row.append("=" if occupied(lane_idx, cx, t) else "~")
            else:
                row.append("-")
        rows.append("".join(row))
    return "\n".join(rows)

@dataclass
class Crossing:
    path: list = field(default_factory=list)
    @property
    def hops(self):
        return max(0, len(self.path) - 1)
    @property
    def score(self):
        return max(0, 1000 - self.hops * 10) if self.path else 0

if __name__ == "__main__":
    path = find_path()
    crossing = Crossing(path or [])
    if path:
        mid = path[len(path) // 2]
        print(render(mid[0], mid[1], mid[2]))
        print(f"\nSafe crossing found in {crossing.hops} hops, score {crossing.score}")
        print("Route:", " -> ".join(f"({x},{y})" for x, y, _ in path))
    else:
        print("No safe crossing found within the time limit.")
