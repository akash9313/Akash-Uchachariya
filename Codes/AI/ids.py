graph = [[] for _ in range(6)]


def DLS(node, goal, depth):
    if node == goal:
        return True

    if depth == 0:
        return False

    for next_node in graph[node]:
        if DLS(next_node, goal, depth - 1):
            return True

    return False


def IDS(start, goal):
    for depth in range(11):
        if DLS(start, goal, depth):
            print(f"Goal found at depth = {depth}")
            return

graph[0] = [1, 2]
graph[1] = [3, 4]
graph[2] = [5]
graph[3] = []
graph[4] = [5]
graph[5] = []

print("IDS:", end=" ")
IDS(0, 5)