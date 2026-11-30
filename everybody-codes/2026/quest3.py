def parse(line: str) -> tuple[list[int], list[int]]:
  bases, values = line.split('-')[1].split()
  return list(map(int, bases)), list(map(int, values))

def iso(line: str) -> int:
  bases, values = parse(line)
  bases, values = bases[::-1], values[::-1]

  r = 0
  exp = 0
  for i in range(len(values)):
    value = values[i]
    base = bases[i % len(bases)]
    r += value * (base ** exp)
    exp += 1
  return r

def iso2(line: str) -> int:
  score = iso(line)
  basestr, valuestr = line.split('-')[1].split()
  # Brute force with a slight optimization based on the fact that the
  # score is always smaller than the input. Thus, we can skip checking
  # inputs in the range [1, score) because they cannot possibly equal the
  # score.
  for x in range(score, int(valuestr)):
    isostr = 'ISO-%s %s' % (basestr, str(x))
    if iso(isostr) == score:
      return 0
  return score

def part1() -> None:
  print(sum(iso(line) for line in open('quest3.1.txt').read().splitlines()))

def part2() -> None:
  print(sum(iso(line) for line in open('quest3.2.txt').read().splitlines()))

def part3() -> None:
  print(sum(iso2(line) for line in open('quest3.3.txt').read().splitlines()))

part3()
