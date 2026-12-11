from enum import Enum
from typing import Optional
from common.ints import ints

data = open('day11.txt').read().splitlines()

class Op(Enum):
  ADD = 1
  SUB = 2

class Cond(Enum):
  LT = 1
  GT = 2

Instr = tuple[Op, int, Optional[tuple[Cond, int]]]

def parse() -> list[Instr]:
  r: list[Instr] = []
  for line in data:
    nums = ints(line)
    assert len(nums) in [1, 2], 'bad ints line'
    if ' + ' in line:
      op = Op.ADD
    else:
      assert ' - ' in line, 'bad op line'
      op = Op.SUB

    instr: Instr = op, nums[0], None
    if len(nums) == 2:
      if '>' in line:
        cond = Cond.GT
      else:
        assert '<' in line, 'bad cond line'
        cond = Cond.LT
      instr = instr[0], instr[1], (cond, nums[1])
    r.append(instr)
  return r

def eval(instrs: list[Instr], start: int) -> int:
  acc = start
  for instr in instrs:
    op, opval, cond = instr
    if cond is not None:
      condop, condval = cond
      match condop:
        case Cond.GT:
          if acc <= condval:
            continue
        case Cond.LT:
          if acc >= condval:
            continue
        case _:
          assert False, 'invalid cond'
    match op:
      case Op.ADD:
        acc += opval
      case Op.SUB:
        acc = opval - acc
      case _:
        assert False, 'invalid op'

  return acc

def part1() -> None:
  instrs = parse()
  print('instrs:', len(instrs))
  print(eval(instrs, 2026))

part1()

