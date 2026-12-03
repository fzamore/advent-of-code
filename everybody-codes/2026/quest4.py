from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any, Iterable
from common.ints import ints

@dataclass
class Entry:
  id: int
  quest: int
  part: int
  time: int

def parse(filename: str) -> list[Entry]:
  r = []
  for line in open(filename).read().splitlines():
    id, quest, part, time = ints(line)
    r.append(Entry(id, quest, part, time))
  return r

# Takes a list of sorted (id, value) tuples, returns a list of (place,
# (id, value)) tuples, taking ties into account.
def getStandings(sortedItems: list[tuple[Any, int]]) -> Iterable[tuple[int, tuple[Any, int]]]:
  assert len(sortedItems) > 0, 'getStandings called on empty input'
  place = 1
  tiedCount = 0
  curBest = sortedItems[0][1]
  for id, score in sortedItems:
    if score == curBest:
      tiedCount += 1
    else:
      curBest = score
      place += tiedCount
      tiedCount = 1
    yield (place, (id, score))

def getPointsAwarded(part: int, times: Iterable[tuple[int, int]]) -> list[tuple[int, int]]:
  topScores = {
    1: 50,
    2: 100,
    3: 150,
  }

  sortedTimes = sorted(times, key=lambda x: x[1])

  results = []
  for place, (id, _) in getStandings(sortedTimes):
    score = max(0, topScores[part] - (place - 1))
    results.append((id, score))
  return results

def part1() -> None:
  entries = parse('quest4.1.txt')
  print('entries:', len(entries))
  times: dict[int, int] = Counter()
  for entry in entries:
    times[entry.id] += entry.time
  s = sorted(times.values())
  print(sum((i + 1) * t for (i, t) in enumerate(s)))

def part2() -> None:
  entries = parse('quest4.2.txt')
  print('entries:', len(entries))
  times: dict[int, int] = Counter()
  parts: dict[int, int] = Counter()
  for entry in entries:
    times[entry.id] += entry.time
    parts[entry.id] += 1
  s = sorted((-parts[k], times[k]) for k in times)
  print(sum((i + 1) * v[1] for (i, v) in enumerate(s)))

def part3() -> None:
  entries = parse('quest4.3.txt')
  print('entries:', len(entries))
  data: dict[int, dict[int, dict[int, int]]] = defaultdict(lambda: defaultdict(lambda: {}))
  for entry in entries:
    assert entry.part <= 3, 'bad part'
    assert entry.id not in data[entry.quest][entry.part], 'duplicate entry'
    data[entry.quest][entry.part][entry.id] = entry.time

  scores: dict[int, int] = defaultdict(int)
  for quest in data:
    parts = sorted(set(data[quest].keys()))
    for part in parts:
      assert part > 0, 'parts must be positive'
      if part > 1:
        # As if this weren't complicated enough, we times are cumulative
        # among parts.
        for id in data[quest][part]:
          data[quest][part][id] += data[quest][part - 1][id]

      for id, score in getPointsAwarded(part, data[quest][part].items()):
        scores[id] += score

  sortedScores = [(None, s) for s in sorted(scores.values(), reverse=True)]
  checksum = sum(place * score for (place, (_, score)) in getStandings(sortedScores))
  print(checksum)

part3()
