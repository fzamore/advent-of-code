from collections import Counter
from math import prod

data = open('day1.txt').read().splitlines()

def part1() -> None:
  c = Counter(map(int, data))
  print('len:', len(c))
  print(prod((e[0] for e in c.most_common(3))))

def part2() -> None:
  c = Counter(map(int, data))
  print('len:', len(c))
  print(prod((e[0] for e in c.most_common()[-3:])))

part2()
