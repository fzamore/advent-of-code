from typing import Iterable
from common.arraygrid import ArrayGrid

data = open('day9.txt').read().splitlines()

Coords = tuple[int, int]
Delta = tuple[int, int]

U = (0, -1)
D = (0, 1)
L = (-1, 0)
R = (1, 0)
DELTAS = {U, D, L, R}

def getPossibleConnections(grid: ArrayGrid, x: int, y: int) -> tuple[set[Delta], set[Delta]]:
  undamaged = set()
  damaged = set()
  for delta in DELTAS:
    dx, dy = delta
    nx, ny = x + dx, y + dy
    if not grid.areCoordsWithinBounds(nx, ny):
      continue
    nv = grid.getValue(nx, ny)
    if nv == '#':
      continue
    elif nv == '.':
      damaged.add(delta)
    elif (-dx, -dy) in getPossibleDirections(nv):
      # We need to check the reverse direction of the adjacent tile.
      undamaged.add(delta)

  return undamaged, damaged

# I stole this from reddit. If a damaged trace has adjacent traces such
# that one is undamaged and two are damaged, follow the undamaged trace
# until you find another damaged trace. If the resulting damaged trace is
# adjacent to the original trace, then remove it from the set of damaged
# traces. This will leave you with one undamaged trace and one damaged
# trace, and they can be connected.
def removedClosedLoopsFromDamaged(
  grid: ArrayGrid,
  x: int,
  y: int,
  undamaged: set[Delta],
  damaged: set[Delta],
) -> None:
  if not (len(undamaged) == 1 and len(damaged) == 2):
    # We can't do any filtering unless we have one undamaged and two damaged traces.
    # return damaged
    return

  dx, dy = list(undamaged)[0]
  tx, ty = findNextDamagedTrace(grid, x, y, dx, dy)

  adelta = tx - x, ty - y
  if adelta in DELTAS:
    # This damaged trace is adjacent to our initial trace. Remove it from
    # our list of possibilities, since adding a connection here would
    # create a closed loop.
    damaged.remove(adelta)

def doPass(grid: ArrayGrid, *, checkClosedLoops: bool = False) -> int:
  updates = []
  for x, y, v in grid.getItems():
    if v != '.':
      continue
    undamaged, damaged = getPossibleConnections(grid, x, y)
    assert len(undamaged) <= 2, 'too many undamaged connections'
    if checkClosedLoops:
      removedClosedLoopsFromDamaged(grid, x, y, undamaged, damaged)
    connections = undamaged if len(undamaged) == 2 else damaged | undamaged
    if len(connections) != 2:
      continue
    updates.append((x, y, getTileForDeltas(connections)))

  for x, y, update in updates:
    grid.setValue(x, y, update)

  return len(updates)

def getPrintTime(grid: ArrayGrid) -> int:
  times = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
    '.': 0,
    '#': 0,
  }
  r = 0
  for x, y, v in grid.getItems():
    pos = 1 + y + 1000 * x
    r += times[v] * pos
  return r

def getTileToDeltasMap() -> dict[str, Iterable[Delta]]:
  return {
    '-': [L, R],
    '|': [U, D],
    'F': [R, D],
    '7': [L, D],
    'J': [L, U],
    'L': [R, U],
  }

def getPossibleDirections(v: str) -> Iterable[Delta]:
  return getTileToDeltasMap()[v]

def getTileForDeltas(deltas: Iterable[Delta]) -> str:
  assert len(list(deltas)) == 2, 'can only get tile for two deltas'
  return [k for (k, v) in getTileToDeltasMap().items() if set(v) == set(deltas)][0]

def findNextDamagedTrace(grid: ArrayGrid, x: int, y: int, dx: int, dy: int) -> Coords:
  px, py = x, y
  nx, ny = x + dx, y + dy
  while (nv := grid.getValue(nx, ny)) != '.':
    directions = [(ndx, ndy) for (ndx, ndy) in getPossibleDirections(nv) if nx + ndx != px or ny + ndy != py]
    assert len(directions) == 1, 'bad directions'
    for ndx, ndy in directions:
      assert (ndx, ndy) in DELTAS, 'bad delta'
      if nx + ndx == px and ny + ndy == py:
        continue
      px, py = nx, ny
      nx += ndx
      ny += ndy
  return nx, ny

def part1() -> None:
  grid = ArrayGrid.gridFromInput(data)
  w, h = grid.getWidth(), grid.getHeight()
  print('grid:', w, h)

  while doPass(grid) > 0:
    pass
  print(getPrintTime(grid))

def part2() -> None:
  grid = ArrayGrid.gridFromInput(data)
  w, h = grid.getWidth(), grid.getHeight()
  print('grid:', w, h)

  grid.print2D()
  while doPass(grid, checkClosedLoops=True) > 0:
    pass
  grid.print2D()

  print(getPrintTime(grid))

part2()
