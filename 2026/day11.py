from enum import Enum
from typing import Optional
from common.ints import ints
from common.ranges import Range, intersectRanges
import sys

data = open('day11.txt').read().splitlines()
INF = sys.maxsize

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
    for num in nums:
      assert num != 0, 'num cannot be zero'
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

def eval(instr: Instr, acc: int) -> int:
  op, opval, cond = instr
  if cond is not None:
    condop, condval = cond
    match condop:
      case Cond.GT:
        if acc <= condval:
          return acc
      case Cond.LT:
        if acc >= condval:
          return acc
      case _:
        assert False, 'invalid cond'
  match op:
    case Op.ADD:
      return acc + opval
    case Op.SUB:
      return opval - acc
    case _:
      assert False, 'invalid op'

def evalAll(instrs: list[Instr], start: int) -> int:
  acc = start
  for instr in instrs:
    acc = eval(instr, acc)
  return acc

def reverseInstr(instr: Instr, target: int) -> int:
  op, opval, _ = instr
  if op == Op.ADD:
    return target - opval
  else:
    assert op == Op.SUB, 'bad op'
    return opval - target

def consolidateRanges(ranges: list[Range]) -> list[Range]:
  if len(ranges) <= 1:
    return ranges

  assert len(set(ranges)) == len(ranges), 'duplicate ranges'

  # Process the ranges in order.
  sortedRanges = sorted(ranges)
  start, end = sortedRanges[0]
  result = []
  for r1, r2 in sortedRanges[1:]:
    if r1 == end + 1:
      end = r2
    else:
      assert start <= end, 'bad range spec'
      result.append((start, end))
      start, end = r1, r2

  # Add the final range.
  assert start <= end, 'bad range spec'
  result.append((start, end))

  return result

def reverseRange(instr: Instr, rng: Range) -> Range:
  r1, r2  = rng
  nr1, nr2 = reverseInstr(instr, r1), reverseInstr(instr, r2)
  return (min(nr1, nr2), max(nr1, nr2))

# Takes an instruction and a list of ranges that the instruction can
# resolve to, and returns a list of source ranges that would yield the
# given ranges.
def reverseRanges(instr: Instr, ranges: list[Range]) -> list[Range]:
  _, __, cond = instr
  nranges = []
  for rng in ranges:
    rrng = reverseRange(instr, rng)
    if cond is None:
      # This is a non-conditional instruction. Append the single reversed
      # range and move on.
      nranges.append(rrng)
      continue

    # At this point, we have a potential branch. Intersect our reverse
    # range with the two possible conditions.
    condop, condval = cond
    if condop == Cond.LT:
      rng1 = intersectRanges(rrng, (-INF, condval - 1))
      rng2 = intersectRanges((condval, INF), rng)
    else:
      assert condop == Cond.GT, 'bad condop'
      rng1 = intersectRanges(rrng, (condval + 1, INF))
      rng2 = intersectRanges((-INF, condval), rng)
    nranges.extend(x for x in (rng1, rng2) if x is not None)

  if cond is not None:
    # If branched, we need to consolidate ranges to reduce the quantity of
    # ranges (but the represented data will remain the same).
    nranges = consolidateRanges(nranges)

  return nranges

def part1() -> None:
  instrs = parse()
  print('instrs:', len(instrs))
  print(evalAll(instrs, 2026))

def part2() -> None:
  instrs = parse()
  n = len(instrs)
  print('instrs:', n)

  target = 2026
  ranges = [(target, target)]
  for i in range(n):
    j = n - i - 1
    print('instr:', j, len(ranges))
    ranges = reverseRanges(instrs[j], ranges)
  print(sum(r2 - r1 + 1 for r1, r2 in ranges))

part2()

