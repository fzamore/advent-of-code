from collections import defaultdict
from itertools import combinations
from common.ints import ints

data = open('day7.txt').read().splitlines()

Coords = tuple[int, int]
Knowns = dict[str, Coords]
Rule = tuple[str, str, str] | tuple[str, str, str, str]
DiffPair = tuple[str, str, tuple[int, int]]
Equivalencies = dict[str, set[str]]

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

# This mess handles deliberately redundant / tricky cases in the
# input like the following:
#
#   XX is between AA and BB
#   YY is between AA and BB
#
# In these cases, you can trivially conclude that XX == YY.
def buildEquivalencies(rules: list[Rule]) -> Equivalencies:
  result = defaultdict(set)
  for rule1, rule2 in combinations(rules, 2):
    if len(rule1) != 3 or len(rule2) != 3:
      continue

    def add(p1, p2):
      result[p1].add(p2)
      result[p2].add(p1)

    btw1, p11, p12 = rule1
    btw2, p21, p22 = rule2
    if (p21 == p11 and p22 == p12) or (p21 == p12 and p22 == p11):
      add(btw1, btw2)
    if btw2 == btw1 and p22 == p12:
      add(p21, p11)
    if btw2 == btw1 and p21 == p12:
      add(p22, p11)
    if btw2 == btw1 and p21 == p11:
      add(p22, p12)
    if btw2 == btw1 and p22 == p11:
      add(p21, p12)

  return result

def doPass(knowns: Knowns, rules: list[Rule], equivalencies: Equivalencies = {}) -> list[str]:
  learned = {}
  for rule in rules:
    if len(rule) == 4:
      # Diff-based rule.
      src, dx, dy, dst = rule
      if dst in knowns and src in knowns:
        # We know both values. Skip.
        continue
      elif dst in knowns and src not in knowns:
        kx, ky = knowns[dst]
        learned[src] = kx + int(dx), ky + int(dy)
      elif dst not in knowns and src in knowns:
        kx, ky = knowns[src]
        learned[dst] = kx - int(dx), ky - int(dy)

    else:
      # "Between" rule.
      assert len(rule) == 3, 'bad data'
      btw, p1, p2 = rule
      inKnowns = [p for p in [btw, p1, p2] if p in knowns]
      if len(inKnowns) == 3:
        # We know all three values. Skip.
        continue
      elif p1 in knowns and p2 in knowns and btw not in knowns:
        (p1x, p1y), (p2x, p2y) = knowns[p1], knowns[p2]
        # This is weaksauce. These values will sometimes be silently
        # truncated, but it doesn't affect the answer.
        if (p1x + p2x) % 2 != 0 or (p1y + p2y) % 2 != 0:
          print('WARNING: Division Truncation')
        learned[btw] = (p1x + p2x) // 2, (p1y + p2y) // 2
      elif p1 in knowns and p2 not in knowns and btw in knowns:
        (p1x, p1y), (kx, ky) = knowns[p1], knowns[btw]
        learned[p2] = 2 * kx - p1x, 2 * ky - p1y
      elif p1 not in knowns and p2 in knowns and btw in knowns:
        (p2x, p2y), (kx, ky) = knowns[p2], knowns[btw]
        learned[p1] = 2 * kx - p2x, 2 * ky - p2y
      elif len(inKnowns) == 1:
        # Only one point is known. We can't derive the other two
        # mathematically, so check our equivalencies.
        equivalencesToCheck = [btw, p1, p2]
        for p in equivalencesToCheck:
          for equiv in equivalencies.get(p, set()):
            assert equiv is not None, 'null equivalency'
            if p in knowns and equiv not in knowns:
              learned[equiv] = knowns[p]

  for p in learned:
    assert p not in knowns, 'already learned'
    knowns[p] = learned[p]

  return list(learned.keys())

# I stole this from Reddit. The input is intentionally constructed to
# include several rulesets like the following:
#
#   AA is dx,dy from BB
#   CC is dx,dy from DD
#   XX is between AA and CC
#   YY is between BB and DD
#
# Note that in these rule constructions, the two dx values are equal and
# the two dy values are equal (or they could both be inverses of each
# other). The four points (AA, BB, CC, DD) form a parallelogram, which
# implies that the following rule can be added:
#
#   XX is dx,dy from YY
#
# Which implies that if either XX or YY is known, the other can be derived
# (without knowing the values of AA, BB, CC, or DD). This is crucial to
# getting the correct answer.
def buildDiffPairs(rules: list[Rule]) -> list[DiffPair]:
  matches = []
  for rule1, rule2 in combinations(rules, 2):
    if len(rule1) != 4 or len(rule2) != 4:
      continue

    src1, sdx1, sdy1, dst1 = rule1
    src2, sdx2, sdy2, dst2 = rule2

    dx1, dy1, dx2, dy2 = map(int, (sdx1, sdy1, sdx2, sdy2))

    if rule1[0] == rule2[0] or rule1[3] == rule2[3]:
      continue

    if dx1 == dx2 and dy1 == dy2:
      matches.append((
        (src1, (dx1, dy1), dst1),
        (src2, (dx2, dy2), dst2),
      ))
    elif dx1 == -dx2 and dy1 == -dy2:
      matches.append((
        (src1, (dx1, dy1), dst1),
        (dst2, (-dx2, -dy2), src2),
      ))

  pairs = []
  for m1, m2 in matches:
    btw1, btw2 = None, None
    m1p1, (dx1, dy1), m1p2 = m1
    m2p1, (dx2, dy2), m2p2 = m2

    assert dx1 == dx2 and dy1 == dy2, 'bad match'

    for rule in rules:
      if len(rule) != 3:
        continue

      btw, p1, p2 = rule
      if (p1 == m1p1 and p2 == m2p1) or (p1 == m2p1 and p2 == m1p1):
        btw1 = btw
      if (p1 == m1p2 and p2 == m2p2) or (p1 == m2p2 and p2 == m1p2):
        btw2 = btw
    assert btw1 is not None and btw2 is not None, 'did not find between points'
    pairs.append((btw1, btw2, (dx1, dy1)))
  return pairs

def part1() -> None:
  knowns, rules = parse()
  print('data:', len(knowns), len(rules))

  target = 'SHOVEL'
  while target not in knowns:
    doPass(knowns, rules)
  x, y = knowns[target]
  print('%d,%d' % (x, y))

def part2() -> None:
  knowns, rules = parse()
  print('data:', len(knowns), len(rules))

  pairs = buildDiffPairs(rules)
  print('diff pairs:', len(pairs))

  equivalencies = buildEquivalencies(rules)
  print('equivalencies:', len(equivalencies))

  # Append all the new diffpair-based rules as "B is dx,dy from A" rules.
  for src, dst, (dx, dy) in pairs:
    rules.append((src, str(dx), str(dy), dst))

  target = 'X'
  while target not in knowns:
    learned = doPass(knowns, rules, equivalencies)
    assert len(learned) > 0, 'did not learn anything'
    print(learned, len(knowns), len(rules))
  x, y = knowns[target]
  print('%d,%d' % (x, y))

part2()
