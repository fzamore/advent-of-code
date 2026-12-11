from typing import Iterable
from common.graphtraversal import bfs
from common.shortestpath import astar
from common.arraygrid import ArrayGrid

data = open('day10.txt').read().splitlines()

Coords = tuple[int, int]
Delta = tuple[int, int]
Node = tuple[Coords, ...]
L = (-1, 0)
R = (1, 0)
U = (0, -1)
D = (0, 1)
DELTAS = [D, R, L, U]

def parse() -> list[ArrayGrid]:
  r = []
  p = 0
  for i, line in enumerate(data):
    if line == '':
      r.append(ArrayGrid.gridFromInput(data[p:i]))
      p = i + 1
  r.append(ArrayGrid.gridFromInput(data[p:]))
  return r

def doBfs(grid: ArrayGrid, start: Coords, ends: set[Coords]) -> int:
  def getAdj(pos: Coords) -> Iterable[Coords]:
    x, y = pos
    for ax, ay, av in grid.getAdjacentItems(x, y):
      if av != '#':
        yield ax, ay

  def isDone(pos: Coords) -> bool:
    return pos in ends

  r = bfs(start, getAdj, isEndNode=isDone)
  endDists = [r[p] for p in r if p in ends]
  assert len(endDists) == 1, 'robot found multiple ends'
  return endDists[0]

def tryMove(grid: ArrayGrid, pos: Coords, delta: Delta) -> Coords:
  (x, y), (dx, dy) = pos, delta
  nx, ny = x + dx, y + dy
  return (x, y) if grid.getValue(nx, ny) == '#' else (nx, ny)

def doBroadcastAStar(grid: ArrayGrid, pgrid: ArrayGrid, robots: Node, ends: set[Coords]) -> int:
  def getAdj(node: Node) -> Iterable[tuple[Node, int]]:
    for delta in DELTAS:
      moves: list[Coords] = []
      for pos in node:
        nx, ny = tryMove(grid, pos, delta)
        moves.append((nx, ny))

      if set(moves) == set(node):
        # None of the robots moved. Skip.
        continue

      yield tuple(moves), 1

  def isDone(node: Node) -> bool:
    return all(r in ends for r in node)

  def heuristic(node: Node) -> int:
    # Returns the largest shortest-path among all robots. This is
    # guaranteed to never exceed the actual number of steps needed to
    # reach the goal.
    return max(pgrid.getValue(x, y) for (x, y) in node)

  r = astar(robots, getAdj, isDone, heuristic)
  return int(r[1])

# Does a reverse BFS, starting at the given end node, to compute the
# distance to the goal from every node in the grid, and stores the results
# in the resulting pgrid parameter.
def reverseBfs(grid: ArrayGrid, pgrid: ArrayGrid, end: Coords) -> None:
  def getAdj(pos: Coords) -> Iterable[Coords]:
    x, y = pos
    for ax, ay, av in grid.getAdjacentItems(x, y):
      if av != '#':
        yield ax, ay

  def visit(pos: Coords, steps: int) -> bool:
    x, y = pos
    assert not pgrid.hasValue(x, y), 'pgrid already has value'
    pgrid.setValue(x, y, steps)
    return True

  bfs(end, getAdj, visitNode=visit)

def preprocessGrid(grid: ArrayGrid, ends: set[Coords]) -> ArrayGrid:
  pgrid = ArrayGrid(grid.getWidth(), grid.getHeight())
  for end in ends:
    reverseBfs(grid, pgrid, end)
  return pgrid

def solveGrid(grid: ArrayGrid, *, isBroadcast: bool) -> int:
  robots = set()
  ends = set()
  for x, y, v in grid.getItems():
    if v == '@':
      robots.add((x, y))
    if v == 'S':
      ends.add((x, y))

  assert len(robots) > 0, 'did not find robots'
  if not isBroadcast:
    return sum(doBfs(grid, r, ends) for r in robots)

  pgrid = preprocessGrid(grid, ends)
  return doBroadcastAStar(grid, pgrid, tuple(robots), ends)

def solve(grids: list[ArrayGrid], *, isBroadcast: bool = False) -> int:
  ans = 1
  for grid in grids:
    steps = solveGrid(grid, isBroadcast=isBroadcast)
    print('solved:', steps)
    print()
    ans *= steps
  return ans

def part1() -> None:
  grids = parse()
  print('grids:', len(grids))
  print(solve(grids))

def part2() -> None:
  grids = parse()
  print('grids:', len(grids))
  print(solve(grids, isBroadcast=True))

part2()
