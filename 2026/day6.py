from common.ints import ints
from collections import defaultdict
from math import isqrt
from common.graphtraversal import bfs

data = open('day6.txt').read().splitlines()

def parse() -> dict[int, set[int]]:
  d = defaultdict(set)
  for line in data:
    s, v = line.split('-')
    v = ints(v)
    s = int(s)
    assert len(v) > 0, 'no edges from vertex'
    for t in v:
      d[s].add(t)
      d[t].add(s)

  return d

def part1() -> None:
  graph = parse()
  print('size:', len(graph))
  side = isqrt(len(graph))
  print('side:', side)
  assert side * side == len(graph), 'side not sqrt'
  assert side % 2 == 1, 'side not odd'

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
      print(p)
      return
  assert False, 'did not find answer'

part1()
