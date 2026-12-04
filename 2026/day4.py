from itertools import product

data = open('day4.txt').read().splitlines()

def doesPatternMatch(line: str, pattern: list[str]) -> bool:
  assert len(line) >= len(pattern), 'bad pattern'

  for i in range(len(line)):
    if line[i] not in ['?', pattern[i % len(pattern)]]:
      return False
  return True

def findPattern(line: str, chars: set[str]) -> str:
  for s in range(len(line)):
    # Try all possible patterns.
    for pattern in product(chars, repeat=s + 1):
      if doesPatternMatch(line, list(pattern)):
        return ''.join(pattern)

  assert False, str('did not find pattern for str: %s' % line)

def part1() -> None:
  print('data:', len(data))

  ans = 0
  for line in data:
    chars = set(x for x in line if x != '?')
    if len(chars) < 2:
      c = 1
    else:
      pattern = findPattern(line, chars)
      c = len(pattern)
    ans += c
  print(ans)

part1()
