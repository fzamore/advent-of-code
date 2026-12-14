from collections import defaultdict
from enum import Enum
from typing import Iterable
from common.arraygrid import ArrayGrid
from common.graphtraversal import bfs
from common.shortestpath import dijkstraAllNodes

data = open('day12.txt').read().splitlines()

class Side(Enum):
  N = 1
  E = 2
  S = 3
  W = 4

Coords = tuple[int, int]
Room = tuple[str, ArrayGrid, ArrayGrid]
Paths = dict[Side, dict[Side, int]]
RecursiveNode = tuple[Coords, Side]

def parseGrid(start: int) -> ArrayGrid:
  n = len(data)
  i = start
  while i < n and data[i] != '':
    i += 1
  return ArrayGrid.gridFromInput(data[start:i])

def parseRoom(start: int) -> Room:
  line = data[start]
  assert 'Room' in line, 'bad room parsing'

  id = line[6]
  rgrid = parseGrid(start + 2)
  mgrid = parseGrid(start + rgrid.getHeight() + 3)

  return id, rgrid, mgrid

def parse() -> list[Room]:
  r = []
  for i, line in enumerate(data):
    if 'Room' in line:
      r.append(parseRoom(i))
  return r

def getDirCoordsMap(n: int) -> dict[Side, Coords]:
  return {
    Side.N: (n // 2, 0),
    Side.E: (n - 1, n // 2),
    Side.S: (n // 2, n -1),
    Side.W: (0, n // 2),
  }

def getDirCoords(dir: Side, n: int) -> Coords:
  return getDirCoordsMap(n)[dir]

def getDirForCoords(c: Coords, n: int) -> Side:
  return {v: k for k, v in getDirCoordsMap(n).items()}[c]

# Finds all paths through the given grid starting from the given point.
# Returns a mapping of (side where the path exited the grid => path
# length).
def findPathsFromStart(mundaneGrid: ArrayGrid, start: Side) -> dict[Side, int]:
  n = mundaneGrid.getWidth()

  def getAdj(pos: Coords) -> Iterable[Coords]:
    x, y = pos
    for ax, ay, av in mundaneGrid.getAdjacentItems(x, y):
      if av == '.':
        yield ax, ay

  sx, sy = getDirCoords(start, n)
  assert mundaneGrid.getValue(sx, sy) == '.', 'bad start point'
  r = bfs((sx, sy), getAdj)
  result = {}
  for x, y in r:
    if (x, y) not in getDirCoordsMap(n).values():
      # Skip non-edge coordinates.
      continue
    endDir = getDirForCoords((x, y), n)
    if endDir != start:
      # We want to include the start node in the path length.
      result[endDir] = r[x, y] + 1
  return result

# Finds all paths through the given grid (starting from each edge).
def findPathsThroughGrid(mundaneGrid: ArrayGrid) -> Paths:
  w, h = mundaneGrid.getWidth(), mundaneGrid.getHeight()
  assert w == h, 'grids must be square'

  paths: Paths = {}
  for start in Side:
    paths[start] = findPathsFromStart(mundaneGrid, start)
  return paths

def getOppositeCoords(node: RecursiveNode) -> RecursiveNode:
  (ox, oy), dir = node
  match dir:
    case Side.N:
      return (ox, oy - 1), Side.S
    case Side.S:
      return (ox, oy + 1), Side.N
    case Side.W:
      return (ox - 1, oy), Side.E
    case Side.E:
      return (ox + 1, oy), Side.W
  assert False, 'getOppositeCoords failed: %s' % str(node)

def getOppositeSide(side: Side) -> Side:
  match side:
    case Side.N:
      return Side.S
    case Side.S:
      return Side.N
    case Side.W:
      return Side.E
    case Side.E:
      return Side.W
  assert False, 'bad dir'

# The meat of the puzzle. This function takes a recursive grid and
# recursion level, and builds a mapping of how many steps it takes to
# traverse through each room in each direction at that recursive level. It
# does a dijkstra shortest-path by using data gathered from the previous
# recursive level to determine how many underlying steps each "hop" is.
# Each "node" in the dijkstra search is a coordinate of the recursive grid
# as well as the side of the node where the current path entered.
def buildRecursiveLevel(
  rgrid: ArrayGrid,
  level: int,
  prevLevelPaths: dict[str, Paths],
) -> Paths:
  assert level > 0, 'recursive level must be positive'

  def getAdj(node: RecursiveNode) -> Iterable[tuple[RecursiveNode, int]]:
    (x, y), incomingSide = node
    if not rgrid.areCoordsWithinBounds(x, y):
      return

    v = rgrid.getValue(x, y)
    for outgoingSide in prevLevelPaths[v][incomingSide]:
      if outgoingSide == Side.E:
        dx, dy = 1, 0
      elif outgoingSide == Side.W:
        dx, dy = -1, 0
      elif outgoingSide == Side.S:
        dx, dy = 0, 1
      elif outgoingSide == Side.N:
        dx, dy = 0, -1
      else:
        assert False, 'bad side'

      nnode = (x + dx, y + dy), getOppositeSide(outgoingSide)
      steps = prevLevelPaths[v][incomingSide][outgoingSide]
      yield nnode, steps

  result: Paths = defaultdict(dict)
  size = rgrid.getWidth()
  for side in Side:
    start = getDirCoords(side, size), side
    r = dijkstraAllNodes(start, getAdj)
    for node in r:
      (x, y), nside = node
      if not rgrid.areCoordsWithinBounds(x, y):
        # If this is an exit point, store the result.
        result[side][getOppositeSide(nside)] = int(r[node])

  return result

def part1() -> None:
  rooms = parse()
  print('rooms:', len(rooms))

  recursiveGrids, mundaneGrids = {}, {}
  for id, rgrid, mgrid in rooms:
    recursiveGrids[id] = rgrid
    mundaneGrids[id] = mgrid

  mundaneSize = mundaneGrids['T'].getHeight()
  print('mundane size:', mundaneSize)


  # Build recursion level 0 using mundane grids.
  recursivePaths: dict[int, dict[str, Paths]] = {0: {}}
  for id in mundaneGrids:
    paths = findPathsThroughGrid(mundaneGrids[id])
    recursivePaths[0][id] = paths

  print()
  maxLevel = 9
  for level in range(1, maxLevel + 1):
    print('level:', level)
    recursivePaths[level] = {}
    for id in recursiveGrids:
      recursivePaths[level][id] = buildRecursiveLevel(recursiveGrids[id], level, recursivePaths[level - 1])

  # Subtract one to not count the very start as a step.
  print(recursivePaths[maxLevel]['T'][Side.W][Side.E] - 1)

part1()
