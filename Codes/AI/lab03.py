SUNDAY_TIME = 8

activities = {
    "Coding": {
        "duration": 2,
        "utility_a": 8,
        "utility_b": 3
    },
    "Exam Preparation": {
        "duration": 2,
        "utility_a": 9,
        "utility_b": 2
    },
    "Research": {
        "duration": 2,
        "utility_a": 7,
        "utility_b": 4
    },
    "Sleep": {
        "duration": 2,
        "utility_a": 3,
        "utility_b": 8
    },
    "Cooking": {
        "duration": 2,
        "utility_a": 4,
        "utility_b": 7
    },
    "Eating Outside": {
        "duration": 2,
        "utility_a": 5,
        "utility_b": 9
    },
    "Movie": {
        "duration": 2,
        "utility_a": 4,
        "utility_b": 8
    },
    "Games": {
        "duration": 2,
        "utility_a": 5,
        "utility_b": 9
    }
}


minimax_nodes = 0
minimax_evaluated = 0

alphabeta_nodes = 0
alphabeta_evaluated = 0
alphabeta_pruned = 0


def terminal_utility(path):
    a_score = 0
    b_score = 0

    for activity in path:
        a_score += activities[activity]["utility_a"]
        b_score += activities[activity]["utility_b"]

    return a_score - b_score


def minimax(time_left, depth, path):
    global minimax_nodes
    global minimax_evaluated

    minimax_nodes += 1

    if time_left < 2:
        minimax_evaluated += 1
        return terminal_utility(path), path

    if depth % 2 == 0:
        best_score = float("-inf")
        best_path = None

        for activity in activities:
            duration = activities[activity]["duration"]

            if duration <= time_left:
                score, new_path = minimax(
                    time_left - duration,
                    depth + 1,
                    path + [activity]
                )

                if score > best_score:
                    best_score = score
                    best_path = new_path

        return best_score, best_path

    else:
        best_score = float("inf")
        best_path = None

        for activity in activities:
            duration = activities[activity]["duration"]

            if duration <= time_left:
                score, new_path = minimax(
                    time_left - duration,
                    depth + 1,
                    path + [activity]
                )

                if score < best_score:
                    best_score = score
                    best_path = new_path

        return best_score, best_path


def alphabeta(time_left, depth, path, alpha, beta):
    global alphabeta_nodes
    global alphabeta_evaluated
    global alphabeta_pruned

    alphabeta_nodes += 1

    if time_left < 2:
        alphabeta_evaluated += 1
        return terminal_utility(path), path

    if depth % 2 == 0:
        best_score = float("-inf")
        best_path = None

        for activity in activities:
            duration = activities[activity]["duration"]

            if duration <= time_left:
                score, new_path = alphabeta(
                    time_left - duration,
                    depth + 1,
                    path + [activity],
                    alpha,
                    beta
                )

                if score > best_score:
                    best_score = score
                    best_path = new_path

                alpha = max(alpha, best_score)

                if alpha >= beta:
                    alphabeta_pruned += 1

                    print(
                        "Pruned remaining branches after:",
                        activity,
                        "| Alpha =", alpha,
                        "| Beta =", beta
                    )

                    break

        return best_score, best_path

    else:
        best_score = float("inf")
        best_path = None

        for activity in activities:
            duration = activities[activity]["duration"]

            if duration <= time_left:
                score, new_path = alphabeta(
                    time_left - duration,
                    depth + 1,
                    path + [activity],
                    alpha,
                    beta
                )

                if score < best_score:
                    best_score = score
                    best_path = new_path

                beta = min(beta, best_score)

                if alpha >= beta:
                    alphabeta_pruned += 1

                    print(
                        "Pruned remaining branches after:",
                        activity,
                        "| Alpha =", alpha,
                        "| Beta =", beta
                    )

                    break

        return best_score, best_path


print("\n MINIMAX \n")

score, path = minimax(
    SUNDAY_TIME,
    0,
    []
)

print("Optimal path:")
print(" -> ".join(path))
print("Final utility for A:", score)
print("Nodes generated:", minimax_nodes)
print("Nodes evaluated:", minimax_evaluated)
print("Nodes pruned:", 0)


print("\n ALPHA-BETA \n")

score2, path2 = alphabeta(
    SUNDAY_TIME,
    0,
    [],
    float("-inf"),
    float("inf")
)

print("\nOptimal path:")
print(" -> ".join(path2))
print("Final utility for A:", score2)
print("Nodes generated:", alphabeta_nodes)
print("Nodes evaluated:", alphabeta_evaluated)
print("Nodes pruned:", alphabeta_pruned)


print("\nCOMPARISON\n")

print("Minimax path:   ", " -> ".join(path))
print("Alpha-Beta path:", " -> ".join(path2))

print("\nMinimax utility:", score)
print("Alpha-Beta utility:", score2)

if score == score2 and path == path2:
    print("\nBoth algorithms produced the same decision.")
else:
    print("\nThe algorithms produced different paths.")