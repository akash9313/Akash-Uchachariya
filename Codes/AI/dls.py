graph = [[] for _ in range(6)]


def DLS(node, goal, depth):
    print(node, end=" ")

    if node == goal:
        return True

    if depth == 0:
        return False

    for next_node in graph[node]:
        if DLS(next_node, goal, depth - 1):
            return True

    return False

graph[0] = [1, 2]
graph[1] = [3, 4]
graph[2] = [5]
graph[3] = []
graph[4] = [5]
graph[5] = []

print("DLS:", end=" ")
DLS(0, 5, 3)