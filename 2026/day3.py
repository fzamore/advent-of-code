from common.arraygrid import ArrayGrid

data = open('day3.txt').read().splitlines()

def hasSquare(grid: ArrayGrid, x: int, y: int, size: int) -> bool:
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
      if hasSquare(grid, x, y, s):
        ans += 1
  print(ans)

part1()
