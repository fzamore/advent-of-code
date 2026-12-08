data = open('day8.txt').read().splitlines()

def part1() -> None:
  seed = data[0].split()[1]
  start = int(data[1].split()[2])
  length = int(data[2].split()[2])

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

part1()
