from itertools import permutations

from common.arraygrid import ArrayGrid

data = open('day3.txt').read().splitlines()

def hasSquareAlignedWithGrid(grid: ArrayGrid, x: int, y: int, size: int) -> bool:
  corners = [
    (x, y),
    (x + size, y),
    (x, y + size),
    (x + size, y + size),
  ]
  return all(
    grid.areCoordsWithinBounds(nx, ny) and grid.getValue(nx, ny) == '#' \
    for (nx, ny) in corners
  )

def hasSquareAnyRotation(grid: ArrayGrid, x1: int, y1: int, x2: int, y2: int) -> bool:
  if x2 <= x1 or y2 < y1:
    # Ensure that we're only considering squares where (x1, y1) is the top
    # coordinate (or top-left in the case where the square is aligned with
    # the grid).
    return False

  dx, dy = x2 - x1, y2 - y1
  assert dx >= 0 and dy >= 0, 'bad math'

  oppositeCorners = [
    (x1 - dy, y1 + dx),
    (x2 - dy, y2 + dx),
  ]
  return all(grid.areCoordsWithinBounds(x, y) and grid.hasValue(x, y) for (x, y) in oppositeCorners)

# Note that I could change part1 to use a generalized version of part2 to speed it up.
def part1() -> None:
  grid = ArrayGrid.gridFromInput(data)
  w, h = grid.getWidth(), grid.getHeight()
  print('grid:', w, h)

  ans = 0
  for x, y in grid.getAllCoords():
    # Check all possible square sizes starting at (x, y). We include an
    # optimization to limite the number of sizes we check so we don't
    # check squares that go off the edge of the grid.
    for s in range(1, w - x):
      if hasSquareAlignedWithGrid(grid, x, y, s):
        ans += 1
  print(ans)

def part2() -> None:
  grid = ArrayGrid.gridFromInput(data, lambda x: None if x == '.' else x)
  w, h = grid.getWidth(), grid.getHeight()
  print('grid:', w, h)

  # This approach takes the pairwise list of all points in the grid (it
  # considers both (p1, p2) and (p2, p1)), and determines if there is a
  # square such that p1 is the top of the square and p2 is the next point
  # in the square heading clockwise. Each such check can be done in
  # constant time by checking whether the other two corners of the square
  # exist in the grid.
  coords = set((x, y) for (x, y, v) in grid.getItems() if v is not None)
  print(sum(1 if hasSquareAnyRotation(grid, x1, y1, x2, y2) else 0 for (x1, y1), (x2, y2) in permutations(coords, 2)))

part2()
