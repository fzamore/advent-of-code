from itertools import product
from typing import Optional, Sequence

data = open('day4.txt').read().splitlines()

def doesPatternMatch(line: str, pattern: Sequence[str]) -> bool:
  assert len(pattern) > 0, 'empty pattern'
  assert len(line) >= len(pattern), 'pattern too short'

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

# Applies the pattern to the given line starting at the given index.
# Returns a new (potentially more specific) pattern if there is a match.
def applyPattern(line: str, start: int, pattern: list[str]) -> Optional[list[str]]:
  result: list[str] = []
  # Iterate through as much of the pattern as we can.
  for i in range(min(len(pattern), len(line) - start)):
    linech = line[start + i]
    patternch = pattern[i]
    if linech == '?':
      # Line character is a wildcard. Any pattern character is fine.
      result.append(patternch)
    elif patternch == '?' or linech == patternch:
      # Pattern is a wildcard or matches the line character. Use the line character.
      result.append(linech)
    else:
      # Mismatch between line and pattern. Stop.
      return None
  return result

def part1() -> None:
  print('data:', len(data))

  ans = 0
  for line in data:
    chars = set(x for x in line if x != '?')
    # If there are fewer than two non-? characters, the length of the
    # shortest pattern is one.
    if len(chars) < 2:
      c = 1
    else:
      pattern = findPattern(line, chars)
      c = len(pattern)
    ans += c
  print(ans)

def part2() -> None:
  line = ''.join(data)
  print('line:', len(line))

  i = 1
  while True:
    pattern = list(line[:i])
    # Iterate over the input string in increments of the pattern length,
    # and narrow down the pattern as we go.
    for start in range(0, len(line), len(pattern)):
      p = applyPattern(line, start, pattern)
      if p is None:
        # This pattern is bad. Stop.
        break
      assert len(p) <= len(pattern), 'bad matching'
      if len(p) < len(pattern):
        # We have found a partial match. We must be at the end of the string. We have our answer.
        assert start + len(p) == len(line), 'bad math'
        print(i)
        return
      pattern = p
    i += 1

part2()
