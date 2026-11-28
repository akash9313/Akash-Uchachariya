graph = [[] for _ in range(6)]
visited = [False] * 6


def DFS(node, goal):
    print(node, end=" ")

    if node == goal:
        return

    visited[node] = True

    for next_node in graph[node]:
        if not visited[next_node]:
            DFS(next_node, goal)

            if visited[goal]:
                return


# Define graph
graph[0] = [1, 2]
graph[1] = [3, 4]
graph[2] = [5]
graph[3] = []
graph[4] = [5]
graph[5] = []


# Run DFS
print("DFS:", end=" ")
DFS(0, 5)