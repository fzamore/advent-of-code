import sys
from enum import Enum
from itertools import product
from typing import Iterable
from common.graphtraversal import bfs

data = open('day5.txt').read().split()

# Needed for the recursion-based DFS.
sys.setrecursionlimit(5000)

class Op(Enum):
  APP = 1
  MUL = 2
  DIV = 3
  REP = 4
  OCT = 5
  BKP = 6

Instr = tuple[Op, int, int]

def parse() -> Iterable[Instr]:
  for s in data:
    s = s[1:-1]
    if s[0] == '*':
      yield Op.MUL, int(s[1]), 0
    elif s[0] == '/':
      yield Op.DIV, int(s[1]), 0
    elif s == 'oct':
      yield Op.OCT, 0, 0
    elif s == 'bksp':
      yield Op.BKP, 0, 0
    elif '->' in s:
      p1, p2 = s.split('->')
      yield Op.REP, int(p1), int(p2)
    else:
      yield Op.APP, int(s), 0

def eval(instr: Instr, v: int) -> int:
  c, p1, p2 = instr
  def t(r: int) -> int:
    # Do not let answers grow beyond 4 digits.
    return r if len(str(r)) <= 4 else v

  match c:
    case Op.APP:
      return t(p1 if v == 0 else int(str(v) + str(p1)))
    case Op.MUL:
      return t(v * p1)
    case Op.DIV:
      return t(v // p1)
    case Op.REP:
      return t(int(str(v).replace(str(p1), str(p2))))
    case Op.OCT:
      return t(int(oct(v)[2:]))
    case Op.BKP:
      return t(0 if v < 10 else int(str(v)[:-1]))

def canProduceValue(instrs: Iterable[Instr], target: int, n: int = 3) -> bool:
  if target == 0:
    return True
  for i1, i2, i3 in product(instrs, repeat=n):
    v = 0
    for i in i1, i2, i3:
      if (v := eval(i, v)) == target:
        return True

  return False

def generateAllValuesDfs(instrs: Iterable[Instr], start: int, cache: set[int]) -> None:
  assert start not in cache, 'already seen value'
  cache.add(start)

  for instr in instrs:
    r = eval(instr, start)
    if r not in cache:
      generateAllValuesDfs(instrs, r, cache)

def generateAllValuesBfs(instrs: Iterable[Instr], start: int) -> Iterable[int]:
  cache = set()
  def getAdj(v: int) -> Iterable[int]:
    return (eval(instr, v) for instr in instrs)

  def visit(v: int, _: int) -> bool:
    cache.add(v)
    return True

  # This works because the underlying BFS implementation will not visit
  # the same node twice.
  bfs(start, getAdj, visitNode=visit)
  return cache

def part1() -> None:
  instrs = list(parse())
  print('instrs:', len(instrs))
  # I got lucky with this N-value.
  n = 1000
  s = 0
  for i in range(n):
    if canProduceValue(instrs, i):
      print(i)
      s += i
  print(s)

def part2() -> None:
  instrs = list(parse())
  print('instrs:', len(instrs))

  # Including both DFS- and BFS-based implementations.

  cache: set[int] = set()
  generateAllValuesDfs(instrs, 0, cache)
  print(sum(cache))

  print(sum(generateAllValuesBfs(instrs, 0)))

part2()
