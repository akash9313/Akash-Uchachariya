import heapq

graph = [[] for _ in range(6)]

h = [5, 3, 2, 4, 1, 0]

visited = [False] * 6


def Greedy(start, goal):
    pq = []

    heapq.heappush(pq, (h[start], start))

    while pq:
        heuristic, node = heapq.heappop(pq)

        if visited[node]:
            continue

        visited[node] = True

        print(node, end=" ")

        if node == goal:
            return

        for next_node in graph[node]:
            if not visited[next_node]:
                heapq.heappush(
                    pq,
                    (h[next_node], next_node)
                )

graph[0] = [1, 2]
graph[1] = [3, 4]
graph[2] = [5]
graph[3] = []
graph[4] = [5]
graph[5] = []

print("Greedy Best-First:", end=" ")
Greedy(0, 5)