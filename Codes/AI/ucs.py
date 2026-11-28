import heapq

graph = [[] for _ in range(6)]
visited = [False] * 6


def UCS(start, goal):
    # (cost, node)
    pq = []

    heapq.heappush(pq, (0, start))

    while pq:
        cost, node = heapq.heappop(pq)

        if visited[node]:
            continue

        visited[node] = True

        print(node, end=" ")

        if node == goal:
            print(f"\nCost = {cost}")
            return

        for next_node, edge_cost in graph[node]:
            if not visited[next_node]:
                heapq.heappush(
                    pq,
                    (cost + edge_cost, next_node)
                )


# Define graph
graph[0] = [(1, 1), (2, 4)]
graph[1] = [(3, 2), (4, 3)]
graph[2] = [(5, 2)]
graph[3] = []
graph[4] = [(5, 1)]
graph[5] = []


# Run UCS
print("UCS:", end=" ")
UCS(0, 5)