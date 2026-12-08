from math import floor, sqrt

data = open('day8.txt').read().splitlines()

def parse() -> tuple[str, int, int]:
  seed = data[0].split()[1]
  start = int(data[1].split()[2])
  length = int(data[2].split()[2])
  return seed, start, length

# There may be a more efficient way to do this. This is very slow in python.
def findSeq(k: int) -> int:
  n = 1
  while n * (n + 1) // 2 <= k:
    n += 1
  return n * (n - 1) // 2

# Returns the index of the character that was used to generate this
# character in the final (very long) string. This function can be called
# repeatedly until it gives a result within the range of the initial seed.
def getPrevIndex(k: int) -> int:
  # This sequence was determined by playing around with the input.
  # Math:
  #   1. Find greatest the greatest value x := n*(n+1)/2 <= k
  #   2. Compute y := sqrt(8x + 1) - 1
  #   3. Return (y - (k - x))
  x = findSeq(k)
  y = floor(sqrt(8 * x + 1)) - 1
  return y - (k - x)

def part1() -> None:
  seed, start, length = parse()

  print('data:', seed, start, length)
  pwd = seed
  i = 1
  while len(pwd) < start + length:
    s = i - 1
    e = s + i
    n = pwd[s:e]
    pwd += n[::-1]
    i += 1
  print(pwd[start - 1:start - 1 + length])

def part2() -> None:
  seed, start, length = parse()
  start += 100_000_000_000_000
  print('data:', seed, len(seed), start, length)

  chars = []
  for i in range(start - 1, start - 1 + length):
    p = i
    # Find the character at index i by finding the prior index in the
    # string used to generate that character.
    while (p := getPrevIndex(p - len(seed))) >= len(seed):
      pass
    chars.append(seed[p])
  print(''.join(chars))

part2()
