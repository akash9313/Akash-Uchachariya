import math
import random

locations = {
    "Jaipur": (26.9124, 75.7873),
    "Jodhpur": (26.2389, 73.0243),
    "Udaipur": (24.5854, 73.7125),
    "Jaisalmer": (26.9157, 70.9083),
    "Bikaner": (28.0229, 73.3119),
    "Ajmer": (26.4499, 74.6399),
    "Pushkar": (26.4897, 74.5511),
    "Mount Abu": (24.5926, 72.7156),
    "Chittorgarh": (24.8887, 74.6269),
    "Kota": (25.2138, 75.8648),
    "Bundi": (25.4305, 75.6499),
    "Alwar": (27.5530, 76.6346),
    "Bharatpur": (27.2152, 77.5030),
    "Sawai Madhopur": (26.0173, 76.3550),
    "Neemrana": (27.9888, 76.3825),
    "Sikar": (27.6094, 75.1399),
    "Mandawa": (28.0559, 75.1490),
    "Barmer": (25.7457, 71.3922),
    "Osian": (26.7290, 72.7340),
    "Ranthambore": (26.0173, 76.5026)
}


def haversine(coord1, coord2):

    lat1, lon1 = coord1
    lat2, lon2 = coord2

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.asin(math.sqrt(a))

    R = 6371

    return R * c


cities = list(locations.keys())
n = len(cities)


distance_matrix = [[0 for _ in range(n)] for _ in range(n)]

for i in range(n):
    for j in range(n):
        distance_matrix[i][j] = haversine(
            locations[cities[i]],
            locations[cities[j]]
        )


def route_distance(route):

    total = 0

    for i in range(n):
        current_city = route[i]
        next_city = route[(i + 1) % n]

        total += distance_matrix[current_city][next_city]

    return total


current_route = list(range(n))
random.shuffle(current_route)

current_distance = route_distance(current_route)

best_route = current_route[:]
best_distance = current_distance

temperature = 10000
cooling_rate = 0.995
minimum_temperature = 0.001

while temperature > minimum_temperature:

    i, j = sorted(random.sample(range(n), 2))

    new_route = current_route[:]

    new_route[i:j + 1] = reversed(new_route[i:j + 1])

    new_distance = route_distance(new_route)

    delta = new_distance - current_distance

    if delta < 0:

        current_route = new_route
        current_distance = new_distance

    else:

        probability = math.exp(-delta / temperature)

        if random.random() < probability:
            current_route = new_route
            current_distance = new_distance

    if current_distance < best_distance:

        best_route = current_route[:]
        best_distance = current_distance

    temperature *= cooling_rate

print("\nOptimal / Near-Optimal Route:")
print("-" * 50)

for i in range(n):
    print(cities[best_route[i]], end=" -> ")

print(cities[best_route[0]])

print("\nTotal Distance:")
print(round(best_distance, 2), "km")