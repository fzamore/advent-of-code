from z3 import Real, Solver, sat, unsat # type: ignore
from common.ints import ints

data = open('day7.txt').read().splitlines()

Coords = tuple[int, int]
Knowns = dict[str, Coords]
Rule = tuple[str, str, str] | tuple[str, str, str, str]

def parse() -> tuple[Knowns, list[Rule]]:
  knowns = {}
  rules: list[Rule] = []
  for line in data:
    v = line.split()
    src = v[0]
    i = ints(line)
    assert len(i) <= 2, 'too many ints'
    if 'at' in line:
      assert src not in knowns, 'duplicate data in input'
      knowns[src] = i[0], i[1]
    elif 'between' in line:
      rules.append((src, v[3], v[5]))
    elif 'from' in line:
      dx, dy = v[2].split(',')
      rules.append((src, dx, dy, v[4]))
    else:
      assert False, 'bad line'
  return knowns, rules

def solve(knowns: Knowns, rules: list[Rule], target: str) -> str:
  # Note that we have to use Z3's "Real". Using "Int" doesn't work.
  targetx = None
  targety = None
  solver = Solver()
  for rule in rules:
    if len(rule) == 3:
      btw, p1, p2 = rule
      btwx, p1x, p2x = map(Real, ['%s_x' % btw, '%s_x' % p1, '%s_x' % p2])
      btwy, p1y, p2y = map(Real, ['%s_y' % btw, '%s_y' % p1, '%s_y' % p2])
      solver.add(btwx == (p1x + p2x) / 2)
      solver.add(btwy == (p1y + p2y) / 2)
    else:
      assert len(rule) == 4, 'bad data'
      src, dxs, dys, dst = rule
      srcx, dstx = map(Real, ['%s_x' % src, '%s_x' % dst])
      srcy, dsty = map(Real, ['%s_y' % src, '%s_y' % dst])
      solver.add(srcx == dstx + int(dxs))
      solver.add(srcy == dsty + int(dys))
      if src == target:
        assert targetx is None and targety is None, 'duplicate target'
        targetx = srcx
        targety = srcy
      elif dst == target:
        assert targetx is None and targety is None, 'duplicate target'
        targetx = dstx
        targety = dsty

  assert targetx is not None and targety is not None, 'did not find target'

  for known in knowns:
    x, y = knowns[known]
    kx, ky = map(Real, ['%s_x' % known, '%s_y' % known])
    solver.add(kx == x)
    solver.add(ky == y)

  assert solver.check() == sat, 'could not find answer'
  model = solver.model()
  x, y = model.eval(targetx), model.eval(targety)
  return '%s,%s' % (x, y)

def part1() -> None:
  knowns, rules = parse()
  print('data:', len(knowns), len(rules))
  print(solve(knowns, rules, 'SHOVEL'))

def part2() -> None:
  knowns, rules = parse()
  print('data:', len(knowns), len(rules))
  print(solve(knowns, rules, 'X'))

part2()
