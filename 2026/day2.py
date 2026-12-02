from typing import Iterable

data = open('day2.txt').read()[:-1]

def compute(pattern: str, path: Iterable[str]) -> int:
  values = dict((c, i) for (i, c) in enumerate(pattern))
  r = 0
  m = len(pattern)
  pos = 'r'
  for c in path:
    # Special-case the situation where the robot goes to the same color
    # twice in a row.
    r += m if (d := (values[c] - values[pos]) % m) == 0 else d
    pos = c
  return r

def part1() -> None:
  print('data:', len(data))
  print(compute('roygbv', data))

def part2() -> None:
  print('data:', len(data))
  pattern = 'roygbv'
  # Sort the string such that all the r's come first, and everything else
  # is sorted in reverse order (by index).
  path = sorted(data, key=lambda x: len(pattern) if x == pattern[0] else pattern.index(x), reverse=True)
  print(compute(pattern, path))

part2()
