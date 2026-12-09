from common.arraygrid import ArrayGrid

data = open('day9.txt').read().splitlines()

def getPossibleConnections(grid: ArrayGrid, x: int, y: int) -> set[tuple[int, int]]:
  deltas = [
    (1, 0),
    (-1, 0),
    (0, 1),
    (0, -1),
  ]
  undamaged = set()
  damaged = set()
  for dx, dy in deltas:
    nx, ny = x + dx, y + dy
    if not grid.areCoordsWithinBounds(nx, ny):
      continue
    nv = grid.getValue(nx, ny)
    valid = False
    match nv:
      case '#':
        continue
      case '|':
        valid = dx == 0
      case '-':
        valid = dy == 0
      case 'F':
        valid = dx == -1 or dy == -1
      case '7':
        valid = dx == 1 or dy == -1
      case 'L':
        valid = dx == -1 or dy == 1
      case 'J':
        valid = dx == 1 or dy == 1
      case '.':
        damaged.add((dx, dy))
      case _:
        assert False, 'bad grid value'
    if valid:
      undamaged.add((dx, dy))

  if len(undamaged) >= 2:
    return undamaged

  return damaged | undamaged

def doPass(grid: ArrayGrid) -> int:
  updates = []
  for x, y, v in grid.getItems():
    if v != '.':
      continue
    connections = getPossibleConnections(grid, x, y)
    if len(connections) != 2:
      continue
    update = None
    if connections == set([(-1, 0), (1, 0)]):
      update = '-'
    elif connections == set([(-1, 0), (0, -1)]):
      update = 'J'
    elif connections == set([(-1, 0), (0, 1)]):
      update = '7'
    elif connections == set([(0, -1), (0, 1)]):
      update = '|'
    elif connections == set([(1, 0), (0, 1)]):
      update = 'F'
    elif connections == set([(0, -1), (1, 0)]):
      update = 'L'
    else:
      assert False, 'bad connections'
    updates.append((x, y, update))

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

def part1() -> None:
  grid = ArrayGrid.gridFromInput(data)
  w, h = grid.getWidth(), grid.getHeight()
  print('grid:', w, h)

  while doPass(grid) > 0:
    pass
  print(getPrintTime(grid))

part1()
