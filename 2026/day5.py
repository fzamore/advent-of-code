from enum import Enum
from itertools import product
from typing import Iterable

data = open('day5.txt').read().split()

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
  match c:
    case Op.APP:
      return p1 if v == 0 else int(str(v) + str(p1))
    case Op.MUL:
      return v * p1
    case Op.DIV:
      return v // p1
    case Op.REP:
      return int(str(v).replace(str(p1), str(p2)))
    case Op.OCT:
      return int(oct(v)[2:])
    case Op.BKP:
      return 0 if v < 10 else int(str(v)[:-1])

def canProduceValue(instrs: Iterable[Instr], target: int) -> bool:
  if target == 0:
    return True
  for i1, i2, i3 in product(instrs, repeat=3):
    v = 0
    for i in i1, i2, i3:
      if (v := eval(i, v)) == target:
        return True

  return False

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

part1()
