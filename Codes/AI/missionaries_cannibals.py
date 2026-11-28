import heapq

def is_valid(m, c):
    if m > 0 and m < c:
        return False

    right_m = 3 - m
    right_c = 3 - c

    if right_m > 0 and right_m < right_c:
        return False

    return True

def heuristic(state):
    m, c, boat = state
    return m + c
def a_star():

    start = (3, 3, 0)
    goal = (0, 0, 1)

    moves = [
        (1, 0),
        (2, 0),
        (0, 1),
        (0, 2),
        (1, 1)
    ]

    pq = []

    h = heuristic(start)

    heapq.heappush(
        pq,
        (h, 0, start, [start])
    )

    visited = set()

    while pq:

        f, cost, state, path = heapq.heappop(pq)

        if state in visited:
            continue

        visited.add(state)

        if state == goal:

            print("Goal Reached!")

            print("\nSolution Path:")

            for s in path:
                print(s)

            print("\nCost =", cost)
            print("Nodes Expanded =", len(visited))

            return

        m, c, boat = state

        for move_m, move_c in moves:

            if boat == 0:
                new_m = m - move_m
                new_c = c - move_c
                new_boat = 1

            else:
                new_m = m + move_m
                new_c = c + move_c
                new_boat = 0
            if 0 <= new_m <= 3 and 0 <= new_c <= 3:
                if is_valid(new_m, new_c):

                    new_state = (
                        new_m,
                        new_c,
                        new_boat
                    )

                    if new_state not in visited:

                        new_cost = cost + 1
                        new_h = heuristic(new_state)
                        new_f = new_cost + new_h

                        new_path = path + [new_state]

                        heapq.heappush(
                            pq,
                            (
                                new_f,
                                new_cost,
                                new_state,
                                new_path
                            )
                        )

    print("Solution not found")


print("A* Search - Missionaries & Cannibals")
print()

a_star()