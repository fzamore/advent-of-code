from typing import Iterable
from common.graphtraversal import bfs

from common.arraygrid import ArrayGrid

data = open('day10.txt').read().splitlines()

Coords = tuple[int, int]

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
      if av in ['.', 'S']:
        yield (ax, ay)

  def isDone(pos: Coords) -> bool:
    return pos in ends

  r = bfs(start, getAdj, isEndNode=isDone)
  endDists = [r[p] for p in r if p in ends]
  assert len(endDists) == 1, 'robot found multiple ends'
  return endDists[0]

def solveGrid(grid: ArrayGrid) -> int:
  robots = []
  ends = set()
  for x, y, v in grid.getItems():
    if v == '@':
      robots.append((x, y))
    if v == 'S':
      ends.add((x, y))

  assert len(robots) > 0, 'did not find robots'
  return sum(doBfs(grid, r, ends) for r in robots)

def part1() -> None:
  grids = parse()
  print('grids:', len(grids))
  ans = 1
  for grid in grids:
    grid.print2D()
    steps = solveGrid(grid)
    print('solved:', steps)
    ans *= steps
  print(ans)

part1()
