from collections import deque

graph = [[] for _ in range(6)]
visited = [False] * 6


def BFS(start, goal):
    q = deque()

    q.append(start)
    visited[start] = True

    while q:
        node = q.popleft()

        print(node, end=" ")

        if node == goal:
            return

        for next_node in graph[node]:
            if not visited[next_node]:
                visited[next_node] = True
                q.append(next_node)


graph[0] = [1, 2]
graph[1] = [3, 4]
graph[2] = [5]
graph[3] = []
graph[4] = [5]
graph[5] = []


print("BFS:", end=" ")
BFS(0, 5)