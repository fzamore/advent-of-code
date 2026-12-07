from common.arraygrid import ArrayGrid
from common.ints import ints
from collections import defaultdict
from math import isqrt
from common.graphtraversal import bfs

data = open('day6.txt').read().splitlines()

Graph = dict[int, list[int]]
Coords = tuple[int, int]

def parse() -> tuple[Graph, int]:
  graph = defaultdict(list)
  for line in data:
    sstr, vstr = line.split('-')
    v = ints(vstr)
    s = int(sstr)
    assert len(v) > 0, 'no edges from vertex'
    for t in v:
      graph[s].append(t)
      graph[t].append(s)

  side = isqrt(len(graph))
  assert side * side == len(graph), 'side not sqrt'
  assert side % 2 == 1, 'side not odd'
  return graph, side

# Populates a grid based on the given top-left corner and point to the
# right of the corner.
def populateGrid(size: int, graph: Graph, corner: int, rightOfCorner: int) -> dict[int, Coords]:
  grid = ArrayGrid(size, size)
  points = {
    corner: (0, 0),
    rightOfCorner: (1, 0),
  }
  for p in points:
    x, y = points[p]
    grid.setValue(x, y, p)

  # Populate the first row of the grid.
  for x in range(1, size - 1):
    cur = grid.getValue(x, 0)
    # Find the next point in the first row by looking for an adjacent
    # point with fewer than four edges that we haven't seen.
    candidates = [x for x in graph[cur] if len(graph[x]) < 4 and x not in points]
    assert len(candidates) == 1, 'bad degree checking in first row'
    next = candidates[0]
    points[next] = x + 1, 0
    grid.setValue(x + 1, 0, next)

  # Populate the rest of grid.
  for y in range(1, size):
    for x in range(size):
      above = grid.getValue(x, y - 1)
      assert above in points, 'missing above node'
      # Find the node adjacent to the above node that we haven't yet seen,
      # which must be the current node.
      candidates = [x for x in graph[above] if x not in points]
      assert len(candidates) == 1, 'bad degree checking'
      cur = candidates[0]
      points[cur] = x, y
      grid.setValue(x, y, cur)

  return points

def part1() -> None:
  graph, side = parse()
  print('side:', side)

  corners = [p for p in graph if len(graph[p]) == 2]
  assert len(corners) == 4, 'graph needs four corners'

  # Run a BFS from each corner. The point that has the same distance from
  # each corner will be the center.
  distancesFromCorners = defaultdict(set)
  for c in corners:
    b = bfs(c, lambda x: graph[x])
    for p in b:
      distancesFromCorners[p].add(b[p])

  for p in distancesFromCorners:
    if len(distancesFromCorners[p]) == 1:
      print('distance to center:', distancesFromCorners[p])
      print(p)
      return
  assert False, 'did not find answer'

def part2() -> None:
  graph, size = parse()

  p1 = 47, 30
  p2 = 29, 59
  p3 = 56, 35
  target = 2026

  corners = [p for p in graph if len(graph[p]) == 2]
  assert len(corners) == 4, 'graph needs four corners'

  # There are eight possible orientations of the grid based on corners
  # alone. Try each one and determine whether the sample points would fit
  # in their relative positions.
  for corner in corners:
    for rightOfCorner in graph[corner]:
      points = populateGrid(size, graph, corner, rightOfCorner)
      comps = (
        (p1, p2, points[1], points[2]),
        (p2, p3, points[2], points[3]),
        (p3, p1, points[3], points[1]),
      )
      if all(x1 - x2 == x3 - x4 and y1 - y2 == y3 - y4 for ((x1, y1), (x2, y2), (x3, y3), (x4, y4)) in comps):
        print('corner:', corner)
        print('p1:', points[1])
        # Adjust the target point accordingly.
        dx, dy = p1[0] - points[1][0], p1[1] - points[1][1]
        print('dx/dy:', dx, dy)
        x, y = points[target]
        print('%d,%d' % (x + dx, y + dy))

part2()
