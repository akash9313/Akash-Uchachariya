import heapq

def heuristic(state, goal):
    distance = 0

    for i in range(9):
        if state[i] == 0:
            continue

        j = goal.index(state[i])

        distance += abs(i // 3 - j // 3)
        distance += abs(i % 3 - j % 3)

    return distance

def print_puzzle(state):
    for i in range(0, 9, 3):
        print(state[i:i + 3])
    print()

def a_star(start, goal):

    pq = []

    h = heuristic(start, goal)

    heapq.heappush(pq, (h, 0, start))

    visited = set()
    nodes_expanded = 0

    while pq:

        f, g, state = heapq.heappop(pq)

        if tuple(state) in visited:
            continue

        visited.add(tuple(state))
        nodes_expanded += 1

        if state == goal:
            print("Goal Reached!")
            print("Cost =", g)
            print("Nodes Expanded =", nodes_expanded)
            return

        blank = state.index(0)

        row = blank // 3
        col = blank % 3

        moves = [
            (-1, 0),
            (1, 0),
            (0, -1),
            (0, 1)
        ]

        for dr, dc in moves:

            new_row = row + dr
            new_col = col + dc

            if 0 <= new_row < 3 and 0 <= new_col < 3:

                new_blank = new_row * 3 + new_col

                new_state = state.copy()

                new_state[blank], new_state[new_blank] = \
                    new_state[new_blank], new_state[blank]

                if tuple(new_state) not in visited:

                    new_g = g + 1
                    new_h = heuristic(new_state, goal)
                    new_f = new_g + new_h

                    heapq.heappush(
                        pq,
                        (new_f, new_g, new_state)
                    )

    print("Solution not found")


start = [
    1, 2, 3,
    4, 0, 6,
    7, 5, 8
]

goal = [
    1, 2, 3,
    4, 5, 6,
    7, 8, 0
]


print("Initial State:")
print_puzzle(start)

print("A* Search:")
a_star(start, goal)