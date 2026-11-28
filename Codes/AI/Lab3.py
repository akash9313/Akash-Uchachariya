from math import inf


class Node:
    def __init__(self, name, utility=None):
        self.name = name
        self.utility = utility
        self.children = []


minimax_nodes = 0
minimax_leaves = 0


def create_two_player_tree():
    root = Node("A")

    coding = Node("Coding")

    game1 = Node("Game")
    game1.children = [
        Node("Reading", 3),
        Node("Movie", -4)
    ]

    eat1 = Node("Eat Outside")
    eat1.children = [
        Node("Reading", 5),
        Node("Movie", -2)
    ]

    sleep1 = Node("Sleep")
    sleep1.children = [
        Node("Reading", 3),
        Node("Movie", -4)
    ]

    coding.children = [game1, eat1, sleep1]

    research = Node("Research")

    game2 = Node("Game")
    game2.children = [
        Node("Reading", 2),
        Node("Movie", -5)
    ]

    eat2 = Node("Eat Outside")
    eat2.children = [
        Node("Reading", 4),
        Node("Movie", -3)
    ]

    sleep2 = Node("Sleep")
    sleep2.children = [
        Node("Reading", 2),
        Node("Movie", -5)
    ]

    research.children = [game2, eat2, sleep2]

    movie = Node("Movie")

    game3 = Node("Game")
    game3.children = [
        Node("Reading", -7),
        Node("Movie", -14)
    ]

    eat3 = Node("Eat Outside")
    eat3.children = [
        Node("Reading", -5),
        Node("Movie", -12)
    ]

    sleep3 = Node("Sleep")
    sleep3.children = [
        Node("Reading", -7),
        Node("Movie", -14)
    ]

    movie.children = [game3, eat3, sleep3]

    root.children = [coding, research, movie]

    return root


def minimax(node, maximizing_player):
    global minimax_nodes
    global minimax_leaves

    minimax_nodes += 1

    if len(node.children) == 0:
        minimax_leaves += 1
        return node.utility

    if maximizing_player:
        best_value = -inf

        for child in node.children:
            value = minimax(child, False)
            best_value = max(best_value, value)

        return best_value

    else:
        best_value = inf

        for child in node.children:
            value = minimax(child, True)
            best_value = min(best_value, value)

        return best_value


def find_minimax_path(node, maximizing_player):
    path = [node.name]

    if len(node.children) == 0:
        return path

    if maximizing_player:
        best_value = -inf
        best_child = None

        for child in node.children:
            value = minimax(child, False)

            if value > best_value:
                best_value = value
                best_child = child

    else:
        best_value = inf
        best_child = None

        for child in node.children:
            value = minimax(child, True)

            if value < best_value:
                best_value = value
                best_child = child

    path.extend(
        find_minimax_path(
            best_child,
            not maximizing_player
        )
    )

    return path


alpha_beta_nodes = 0
alpha_beta_leaves = 0
alpha_beta_pruned = 0


def alpha_beta(node, maximizing_player, alpha, beta):
    global alpha_beta_nodes
    global alpha_beta_leaves
    global alpha_beta_pruned

    alpha_beta_nodes += 1

    if len(node.children) == 0:
        alpha_beta_leaves += 1
        return node.utility

    if maximizing_player:
        best_value = -inf

        for i, child in enumerate(node.children):
            value = alpha_beta(
                child,
                False,
                alpha,
                beta
            )

            best_value = max(best_value, value)
            alpha = max(alpha, best_value)

            if alpha >= beta:
                remaining = len(node.children) - i - 1
                alpha_beta_pruned += remaining
                break

        return best_value

    else:
        best_value = inf

        for i, child in enumerate(node.children):
            value = alpha_beta(
                child,
                True,
                alpha,
                beta
            )

            best_value = min(best_value, value)
            beta = min(beta, best_value)

            if alpha >= beta:
                remaining = len(node.children) - i - 1
                alpha_beta_pruned += remaining
                break

        return best_value


def find_alpha_beta_path(
    node,
    maximizing_player,
    alpha,
    beta
):
    path = [node.name]

    if len(node.children) == 0:
        return path

    if maximizing_player:
        best_value = -inf
        best_child = None

        for child in node.children:
            value = alpha_beta(
                child,
                False,
                alpha,
                beta
            )

            if value > best_value:
                best_value = value
                best_child = child

            alpha = max(alpha, best_value)

            if alpha >= beta:
                break

    else:
        best_value = inf
        best_child = None

        for child in node.children:
            value = alpha_beta(
                child,
                True,
                alpha,
                beta
            )

            if value < best_value:
                best_value = value
                best_child = child

            beta = min(beta, best_value)

            if alpha >= beta:
                break

    path.extend(
        find_alpha_beta_path(
            best_child,
            not maximizing_player,
            alpha,
            beta
        )
    )

    return path


class MaxNNode:
    def __init__(self, name, player, utility=None):
        self.name = name
        self.player = player
        self.utility = utility
        self.children = []


def create_maxn_tree():
    root = MaxNNode("A", 0)

    coding = MaxNNode("Coding", 1)

    game = MaxNNode("Game", 2)

    game.children = [
        MaxNNode(
            "Reading",
            0,
            [8, 2, 3]
        ),
        MaxNNode(
            "Movie",
            0,
            [5, 4, 7]
        )
    ]

    coding.children = [game]

    research = MaxNNode("Research", 1)

    eat_outside = MaxNNode(
        "Eat Outside",
        2
    )

    eat_outside.children = [
        MaxNNode(
            "Reading",
            0,
            [7, 5, 4]
        ),
        MaxNNode(
            "Movie",
            0,
            [4, 7, 6]
        )
    ]

    research.children = [eat_outside]

    movie = MaxNNode("Movie", 1)

    sleep = MaxNNode("Sleep", 2)

    sleep.children = [
        MaxNNode(
            "Reading",
            0,
            [3, 6, 8]
        ),
        MaxNNode(
            "Movie",
            0,
            [2, 8, 7]
        )
    ]

    movie.children = [sleep]

    root.children = [
        coding,
        research,
        movie
    ]

    return root


def max_n(node):
    if len(node.children) == 0:
        return node.utility

    current_player = node.player
    best_utility = None

    for child in node.children:
        child_utility = max_n(child)

        if best_utility is None:
            best_utility = child_utility

        elif (
            child_utility[current_player]
            > best_utility[current_player]
        ):
            best_utility = child_utility

    return best_utility


def find_maxn_path(node):
    path = [node.name]

    if len(node.children) == 0:
        return path

    current_player = node.player
    best_child = None
    best_utility = None

    for child in node.children:
        utility = max_n(child)

        if best_utility is None:
            best_utility = utility
            best_child = child

        elif (
            utility[current_player]
            > best_utility[current_player]
        ):
            best_utility = utility
            best_child = child

    path.extend(find_maxn_path(best_child))

    return path


def main():
    global minimax_nodes
    global minimax_leaves
    global alpha_beta_nodes
    global alpha_beta_leaves
    global alpha_beta_pruned

    print("=" * 60)
    print("LAB 3")
    print("MINIMAX, ALPHA-BETA PRUNING AND MAX-N")
    print("=" * 60)

    root = create_two_player_tree()

    minimax_nodes = 0
    minimax_leaves = 0

    minimax_result = minimax(root, True)
    minimax_path = find_minimax_path(root, True)

    print("\nMINIMAX")
    print("-" * 60)
    print("Player A = MAX")
    print("Player B = MIN")
    print("Optimal Path:", " -> ".join(minimax_path))
    print("Optimal First Activity:", minimax_path[1])
    print("Final Utility:", minimax_result)
    print("Nodes Generated:", minimax_nodes)
    print("Terminal Nodes Evaluated:", minimax_leaves)
    print("Nodes Pruned: 0")

    root = create_two_player_tree()

    alpha_beta_nodes = 0
    alpha_beta_leaves = 0
    alpha_beta_pruned = 0

    alpha_beta_result = alpha_beta(
        root,
        True,
        -inf,
        inf
    )

    alpha_beta_path = find_alpha_beta_path(
        root,
        True,
        -inf,
        inf
    )

    print("\nALPHA-BETA PRUNING")
    print("-" * 60)
    print("Optimal Path:", " -> ".join(alpha_beta_path))
    print(
        "Optimal First Activity:",
        alpha_beta_path[1]
    )
    print("Final Utility:", alpha_beta_result)
    print("Nodes Generated:", alpha_beta_nodes)
    print(
        "Terminal Nodes Evaluated:",
        alpha_beta_leaves
    )
    print(
        "Branches Pruned:",
        alpha_beta_pruned
    )

    print("\nMINIMAX VS ALPHA-BETA")
    print("-" * 60)
    print(
        "Minimax Utility:",
        minimax_result
    )
    print(
        "Alpha-Beta Utility:",
        alpha_beta_result
    )
    print(
        "Minimax Nodes:",
        minimax_nodes
    )
    print(
        "Alpha-Beta Nodes:",
        alpha_beta_nodes
    )
    print(
        "Minimax Leaves:",
        minimax_leaves
    )
    print(
        "Alpha-Beta Leaves:",
        alpha_beta_leaves
    )
    print(
        "Branches Pruned:",
        alpha_beta_pruned
    )

    if minimax_result == alpha_beta_result:
        print(
            "Result: Both algorithms produce "
            "the same optimal utility."
        )

    maxn_root = create_maxn_tree()

    maxn_result = max_n(maxn_root)
    maxn_path = find_maxn_path(maxn_root)

    print("\nMAX-N")
    print("-" * 60)
    print("Player A = 0")
    print("Player B = 1")
    print("Player C = 2")
    print("Turn Order: A -> B -> C -> A")
    print(
        "Selected Path:",
        " -> ".join(maxn_path)
    )
    print(
        "Utility Vector:",
        tuple(maxn_result)
    )
    print("uA =", maxn_result[0])
    print("uB =", maxn_result[1])
    print("uC =", maxn_result[2])

    print("\nFINAL RESULT")
    print("-" * 60)
    print(
        "Minimax Optimal Activity:",
        minimax_path[1]
    )
    print(
        "Minimax Utility:",
        minimax_result
    )
    print(
        "Alpha-Beta Optimal Activity:",
        alpha_beta_path[1]
    )
    print(
        "Alpha-Beta Utility:",
        alpha_beta_result
    )
    print(
        "Max-N Utility Vector:",
        tuple(maxn_result)
    )


if __name__ == "__main__":
    main()