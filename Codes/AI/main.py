from collections import deque


def breadth_first_search(graph, start, target):
    queue = deque([start])
    explored = {start}
    order = []


    while queue:
        current = queue.popleft()
        order.append(current)


        if current == target:
            break


        for neighbor in graph.get(current, []):
            if neighbor not in explored:
                explored.add(neighbor)
                queue.append(neighbor)


    return order


graph = {
    0: [1, 2],
    1: [3, 4],
    2: [5],
    3: [],
    4: [5],
    5: []
}


result = breadth_first_search(graph, 0, 5)


print("BFS:", *result)
