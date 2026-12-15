def part1():
  a = [0]
  for line in open('day1.txt').read().splitlines():
    if line == '':
      a.append(0)
    else:
      a[-1] += int(line)

  print(max(a))

def part2():
  a = [0]
  for line in open('day1.txt').read().splitlines():
    if line == '':
      a.append(0)
    else:
      a[-1] += int(line)

  print(sum(sorted(a, reverse=True)[0:3]))

part2()
