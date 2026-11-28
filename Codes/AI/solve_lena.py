import math
import random
import numpy as np
import scipy.io as sio
import matplotlib.pyplot as plt

MAT_FILE = "scrambled_lena.mat"
GRID = 4
RESTARTS = 80
ITERATIONS = 30000

def load_image(path):
    data = sio.loadmat(path)
    if "Iscrambled" not in data:
        raise KeyError("MAT file must contain a variable named 'Iscrambled'.")
    image = np.asarray(data["Iscrambled"])
    if image.shape != (512, 512):
        raise ValueError(f"Expected a 512x512 image, got {image.shape}.")
    return image.astype(np.float32)

def make_tiles(image):
    tile_size = image.shape[0] // GRID
    return [image[r*tile_size:(r+1)*tile_size, c*tile_size:(c+1)*tile_size]
            for r in range(GRID) for c in range(GRID)]

def edge_costs(tiles):
    """Pairwise edge compatibility; lower is better."""
    n = len(tiles)
    H = np.zeros((n, n), dtype=np.float64)
    V = np.zeros((n, n), dtype=np.float64)
    for i, a in enumerate(tiles):
        for j, b in enumerate(tiles):
            if i == j:
                H[i, j] = V[i, j] = 1e9
                continue
            # Border intensity continuity plus gradient continuity.
            h_int = np.mean(np.abs(a[:, -1] - b[:, 0]))
            h_grad = np.mean(np.abs((a[:, -1] - a[:, -2]) -
                                    (b[:, 1] - b[:, 0])))
            v_int = np.mean(np.abs(a[-1, :] - b[0, :]))
            v_grad = np.mean(np.abs((a[-1, :] - a[-2, :]) -
                                    (b[1, :] - b[0, :])))
            H[i, j] = h_int + 0.7 * h_grad
            V[i, j] = v_int + 0.7 * v_grad
    return H, V

def total_cost(order, H, V):
    g = np.asarray(order).reshape(GRID, GRID)
    return float(np.sum(H[g[:, :-1], g[:, 1:]]) +
                 np.sum(V[g[:-1, :], g[1:, :]]))

def simulated_annealing(H, V, seed):
    rng = random.Random(seed)
    n = GRID * GRID
    order = list(range(n))
    rng.shuffle(order)
    current = total_cost(order, H, V)
    best_order, best_score = order.copy(), current

    # Temperature is in the same scale as the edge costs.
    start_temp, end_temp = 8.0, 0.08
    for step in range(ITERATIONS):
        i, j = rng.sample(range(n), 2)
        order[i], order[j] = order[j], order[i]
        candidate = total_cost(order, H, V)
        t = step / max(1, ITERATIONS - 1)
        temp = start_temp * ((end_temp / start_temp) ** t)

        if candidate <= current or rng.random() < math.exp(
                min(0.0, (current - candidate) / temp)):
            current = candidate
            if current < best_score:
                best_score = current
                best_order = order.copy()
        else:
            order[i], order[j] = order[j], order[i]
    return best_order, best_score

def reconstruct(tiles, order):
    tile_size = tiles[0].shape[0]
    result = np.zeros((GRID * tile_size, GRID * tile_size), dtype=np.uint8)
    grid = np.asarray(order).reshape(GRID, GRID)
    for r in range(GRID):
        for c in range(GRID):
            result[r*tile_size:(r+1)*tile_size,
                   c*tile_size:(c+1)*tile_size] = tiles[grid[r, c]].astype(np.uint8)
    return result

def main():
    image = load_image(MAT_FILE)
    tiles = make_tiles(image)
    H, V = edge_costs(tiles)
    best_order, best_score = None, float("inf")

    for restart in range(RESTARTS):
        order, score = simulated_annealing(H, V, seed=1000 + restart)
        print(f"Restart {restart + 1}/{RESTARTS}: edge score = {score:.2f}")
        if score < best_score:
            best_order, best_score = order, score

    result = reconstruct(tiles, best_order)
    plt.imsave("lena_reconstructed.png", result, cmap="gray", vmin=0, vmax=255)
    plt.figure(figsize=(6, 6))
    plt.imshow(result, cmap="gray", vmin=0, vmax=255)
    plt.title(f"Lena reconstruction (4x4 heuristic), score={best_score:.1f}")
    plt.axis("off")
    plt.tight_layout()
    plt.show()
    print("Saved: lena_reconstructed.png")
    print("This is a heuristic solution; inspect the result before claiming it is fully solved.")

if __name__ == "__main__":
    main()
