data = open('day2.txt').read()[:-1]

def part1() -> None:
  key = 'roygbv'
  values = dict((c, i + 1) for (i, c) in enumerate(key))
  p = 1
  r = 0
  m = len(key)
  print('data:', len(data))
  for c in data:
    d = (values[c] - p) % m
    if d == 0:
      # Special-case the situation where the robot goes to the same color
      # twice in a row.
      d = m
    r += d
    p = (p + d) % m
  print(r)

part1()
