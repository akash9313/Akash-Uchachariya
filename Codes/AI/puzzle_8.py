GOAL_8 = (
    1, 2, 3,
    4, 5, 6,
    7, 8, 0
)

START_8 = (
    1, 2, 3,
    5, 0, 6,
    4, 7, 8
)


def puzzle_neighbors(state):
    zero_index = state.index(0)

    row = zero_index // 3
    col = zero_index % 3

    moves = [
        (-1, 0, "UP"),
        (1, 0, "DOWN"),
        (0, -1, "LEFT"),
        (0, 1, "RIGHT")
    ]

    for dr, dc, action in moves:

        new_row = row + dr
        new_col = col + dc

        if 0 <= new_row < 3 and 0 <= new_col < 3:

            new_index = new_row * 3 + new_col

            new_state = list(state)

            new_state[zero_index], new_state[new_index] = \
                new_state[new_index], new_state[zero_index]

            yield tuple(new_state), action


def misplaced_tiles(state):
    count = 0

    for i in range(9):

        if state[i] != 0 and state[i] != GOAL_8[i]:
            count += 1

    return count


def manhattan_distance(state):
    distance = 0

    for index, tile in enumerate(state):

        if tile == 0:
            continue

        current_row = index // 3
        current_col = index % 3

        goal_index = GOAL_8.index(tile)

        goal_row = goal_index // 3
        goal_col = goal_index % 3

        distance += abs(current_row - goal_row)
        distance += abs(current_col - goal_col)

    return distance


def print_puzzle(state):
    print(
        f"""
+---+---+---+
| {state[0] if state[0] else ' '} | {state[1] if state[1] else ' '} | {state[2] if state[2] else ' '} |
+---+---+---+
| {state[3] if state[3] else ' '} | {state[4] if state[4] else ' '} | {state[5] if state[5] else ' '} |
+---+---+---+
| {state[6] if state[6] else ' '} | {state[7] if state[7] else ' '} | {state[8] if state[8] else ' '} |
+---+---+---+
"""
    )
