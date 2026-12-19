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

def getSideCoordsMap(n: int) -> dict[Side, Coords]:
  return {
    Side.N: (n // 2, 0),
    Side.E: (n - 1, n // 2),
    Side.S: (n // 2, n -1),
    Side.W: (0, n // 2),
  }

def getSideCoords(dir: Side, n: int) -> Coords:
  return getSideCoordsMap(n)[dir]

def getSideForCoords(c: Coords, n: int) -> Side:
  return {v: k for k, v in getSideCoordsMap(n).items()}[c]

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

  sx, sy = getSideCoords(start, n)
  assert mundaneGrid.getValue(sx, sy) == '.', 'bad start point'
  r = bfs((sx, sy), getAdj)
  result = {}
  for x, y in r:
    if (x, y) not in getSideCoordsMap(n).values():
      # Skip non-edge coordinates.
      continue
    endSide = getSideForCoords((x, y), n)
    if endSide != start:
      # We want to include the start node in the path length.
      result[endSide] = r[x, y] + 1
  return result

# Finds all paths through the given grid (starting from each edge).
def findPathsThroughGrid(mundaneGrid: ArrayGrid) -> Paths:
  w, h = mundaneGrid.getWidth(), mundaneGrid.getHeight()
  assert w == h, 'grids must be square'

  paths: Paths = {}
  for start in Side:
    paths[start] = findPathsFromStart(mundaneGrid, start)
  return paths

def getDeltaForSide(side: Side) -> tuple[int, int]:
  return {
    Side.E: (1, 0),
    Side.W: (-1, 0),
    Side.S: (0, 1),
    Side.N: (0, -1),
  }[side]

def getOppositeSide(side: Side) -> Side:
  return {
    Side.N: Side.S,
    Side.S: Side.N,
    Side.W: Side.E,
    Side.E: Side.W,
  }[side]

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

    paths = prevLevelPaths[rgrid.getValue(x, y)][incomingSide]
    for outgoingSide in paths:
      dx, dy = getDeltaForSide(outgoingSide)
      nnode = (x + dx, y + dy), getOppositeSide(outgoingSide)
      steps = paths[outgoingSide]
      yield nnode, steps

  result: Paths = defaultdict(dict)
  size = rgrid.getWidth()
  for side in Side:
    start = getSideCoords(side, size), side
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
