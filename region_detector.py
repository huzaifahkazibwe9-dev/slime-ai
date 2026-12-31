"""Connected colour region detector.

Provides a pure offline function for synthetic boards and a CLI path that
loads the private Level 39 vision fixture only when present. Never claims
gameplay verification or enables taps.
"""

import json
from collections import deque
from pathlib import Path


def find_connected_regions(board, background="cyan"):
    if not isinstance(background, str):
        raise TypeError("background must be a string colour label")
    """Return connected non-background colour regions on a rectangular board.

    Pure function: does not mutate the input board, does not touch the
    filesystem, and never claims verification or gameplay readiness.

    board: list of lists of colour strings (or None).
    background: colour string treated as empty (default "cyan").

    Returns a list of region dicts with keys:
        colour, size, top, bottom, left, right
    """
    if not isinstance(board, list) or not board:
        raise TypeError("board must be a non-empty list of rows")
    if not all(isinstance(row, list) for row in board):
        raise TypeError("board rows must be lists")
    height = len(board)
    width = len(board[0])
    if width == 0 or any(len(row) != width for row in board):
        raise ValueError("board must be a non-empty rectangular grid")

    visited = set()
    regions = []

    for y in range(height):
        for x in range(width):
            colour = board[y][x]
            if colour is None or (isinstance(colour, str) and not colour.strip()):
                continue
            if not isinstance(colour, str):
                raise TypeError("board cells must be strings or None")
            if colour == background or (y, x) in visited:
                continue

            queue = deque([(y, x)])
            visited.add((y, x))
            cells = []

            while queue:
                cy, cx = queue.popleft()
                cells.append((cy, cx))

                for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                    ny, nx = cy + dy, cx + dx
                    if not (0 <= ny < height and 0 <= nx < width):
                        continue
                    if (ny, nx) in visited:
                        continue
                    if board[ny][nx] == colour:
                        visited.add((ny, nx))
                        queue.append((ny, nx))

            ys = [p[0] for p in cells]
            xs = [p[1] for p in cells]
            regions.append({
                "colour": colour,
                "size": len(cells),
                "top": min(ys),
                "bottom": max(ys),
                "left": min(xs),
                "right": max(xs),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            })

    return regions


def _load_and_report(path="data/vision_level39.json"):
    """CLI helper. Loads private fixture only if present; fail-closed otherwise."""
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(
            f"Private vision fixture not found: {path}. "
            "Offline region detection is available via find_connected_regions()."
        )
    with p.open() as f:
        data = json.load(f)
    board = data.get("board")
    if not isinstance(board, list):
        raise ValueError("fixture missing rectangular board")
    regions = find_connected_regions(board)
    print("CONNECTED COLOUR REGIONS")
    print("=" * 55)
    for i, r in enumerate(regions, 1):
        print(
            f"{i:02d}. {r['colour']:8} "
            f"size={r['size']:3} "
            f"rows={r['top']}-{r['bottom']} "
            f"cols={r['left']}-{r['right']}"
        )
    print("\nTOTAL REGIONS:", len(regions))
    print("NON-CYAN CELLS:", sum(r["size"] for r in regions))
    return regions


if __name__ == "__main__":
    _load_and_report()


def find_connected_regions_report(board, background="cyan"):
    """Non-breaking advisory report wrapper around find_connected_regions.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing list-of-region-dicts contract.
    Offline/advisory only. Does not mutate inputs. Always includes
    game_taps_enabled=False, live_execution_allowed=False, and
    gameplay_verified=False. Never enables gameplay taps.
    """
    try:
        result = find_connected_regions(board, background)
        return {
            "ok": True,
            "result": result,
            "error": None,
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
    except (TypeError, ValueError) as exc:
        return {
            "ok": False,
            "result": None,
            "error": str(exc),
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
