from typing import Iterable

data = open('day2.txt').read()[:-1]

def compute(key: str, path: Iterable[str]) -> int:
  values = dict((c, i + 1) for (i, c) in enumerate(key))
  p = 1
  r = 0
  m = len(key)
  for c in path:
    d = (values[c] - p) % m
    if d == 0:
      # Special-case the situation where the robot goes to the same color
      # twice in a row.
      d = m
    r += d
    p = (p + d) % m
  return r

def part1() -> None:
  print('data:', len(data))
  print(compute('roygbv', data))

def part2() -> None:
  print('data:', len(data))
  key = 'roygbv'
  # Sort the string such that all the r's come first, and everything else
  # is sorted in reverse order (by index).
  path = sorted(data, key=lambda x: len(key) if x == key[0] else key.index(x), reverse=True)
  print(compute(key, path))

part2()
