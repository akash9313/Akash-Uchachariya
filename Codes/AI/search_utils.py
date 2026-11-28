def reconstruct_path(parent, start, goal):
    if goal not in parent:
        return None, None

    states = []
    actions = []

    current = goal

    while current is not None:
        states.append(current)

        previous, action = parent[current]

        if action is not None:
            actions.append(action)

        current = previous

    states.reverse()
    actions.reverse()

    return states, actions
