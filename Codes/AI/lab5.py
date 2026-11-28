import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
from sklearn.cluster import KMeans
from itertools import permutations


# 1. Generate 2D Gaussian data
np.random.seed(42)

n_per_cluster = 150

true_means = np.array([
    [2.0, 2.0],
    [6.0, 5.5]
])

# Standard deviations for x and y
true_stds = np.array([
    [1.4, 0.7],
    [0.7, 1.6]
])

true_covariances = np.array([
    np.diag(true_stds[0] ** 2),
    np.diag(true_stds[1] ** 2)
])

X1 = np.random.multivariate_normal(
    true_means[0], true_covariances[0], n_per_cluster
)
X2 = np.random.multivariate_normal(
    true_means[1], true_covariances[1], n_per_cluster
)

X = np.vstack((X1, X2))
y_true = np.array([0] * n_per_cluster + [1] * n_per_cluster)


# 2. GMM using EM from scratch
class GMM_EM:
    def __init__(self, n_components=2, max_iter=100,
                 tol=1e-5, reg_covar=1e-6, random_state=42):
        self.K = n_components
        self.max_iter = max_iter
        self.tol = tol
        self.reg_covar = reg_covar
        self.rng = np.random.default_rng(random_state)
        self.log_likelihoods = []

    def initialize(self, X):
        # Randomly choose initial means from the data
        indices = self.rng.choice(len(X), self.K, replace=False)
        self.means = X[indices].copy()

        # Equal initial mixing probabilities
        self.weights = np.ones(self.K) / self.K

        # Start with the overall feature variances
        initial_var = np.var(X, axis=0) + self.reg_covar
        self.covariances = np.tile(initial_var, (self.K, 1))

    def log_gaussian(self, X, mean, variance):
        d = X.shape[1]
        variance = np.maximum(variance, self.reg_covar)

        return -0.5 * (
            d * np.log(2 * np.pi)
            + np.sum(np.log(variance))
            + np.sum((X - mean) ** 2 / variance, axis=1)
        )

    def e_step(self, X):
        # Calculate log(weight_k * Gaussian_k(x))
        log_prob = np.column_stack([
            np.log(self.weights[k])
            + self.log_gaussian(
                X, self.means[k], self.covariances[k]
            )
            for k in range(self.K)
        ])

        # Stable log-sum-exp
        max_log = np.max(log_prob, axis=1, keepdims=True)
        log_total = (
            max_log
            + np.log(np.sum(np.exp(log_prob - max_log), axis=1,
                            keepdims=True))
        ).ravel()

        responsibilities = np.exp(log_prob - log_total[:, None])

        return responsibilities, np.sum(log_total)

    def m_step(self, X, responsibilities):
        Nk = responsibilities.sum(axis=0) + 1e-12

        # Update mixing weights
        self.weights = Nk / Nk.sum()

        # Update means
        self.means = (responsibilities.T @ X) / Nk[:, None]

        # Update diagonal covariance
        for k in range(self.K):
            diff = X - self.means[k]
            self.covariances[k] = (
                (responsibilities[:, k, None] * diff ** 2).sum(axis=0)
                / Nk[k]
            ) + self.reg_covar

    def fit(self, X):
        self.initialize(X)
        self.log_likelihoods = []

        for iteration in range(self.max_iter):
            # E-step
            responsibilities, log_likelihood = self.e_step(X)
            self.log_likelihoods.append(log_likelihood)

            # M-step
            self.m_step(X, responsibilities)

            # Check convergence
            if iteration > 0:
                change = abs(
                    self.log_likelihoods[-1]
                    - self.log_likelihoods[-2]
                )
                if change < self.tol:
                    self.n_iter_ = iteration + 1
                    self.converged_ = True
                    break
        else:
            self.n_iter_ = self.max_iter
            self.converged_ = False

        self.responsibilities_, self.final_log_likelihood_ = self.e_step(X)
        self.labels_ = np.argmax(self.responsibilities_, axis=1)

        return self

    def predict(self, X):
        responsibilities, _ = self.e_step(X)
        return np.argmax(responsibilities, axis=1)


# Train GMM
gmm = GMM_EM(
    n_components=2,
    max_iter=100,
    tol=1e-5,
    random_state=42
)
gmm.fit(X)


# 3. K-means comparison
kmeans = KMeans(
    n_clusters=2,
    random_state=42,
    n_init=10
)
kmeans.fit(X)
kmeans_labels = kmeans.labels_

# Cluster labels can be swapped, so align predicted labels with
# the true labels for a fair comparison.
def align_labels(predicted, reference):
    best_score = -1
    best_labels = predicted.copy()

    for p in permutations(range(2)):
        mapped = np.array([p[label] for label in predicted])
        score = np.sum(mapped == reference)

        if score > best_score:
            best_score = score
            best_labels = mapped

    return best_labels, best_score / len(reference)

gmm_aligned, gmm_accuracy = align_labels(gmm.labels_, y_true)
kmeans_aligned, kmeans_accuracy = align_labels(kmeans_labels, y_true)

different_indices = np.where(gmm_aligned != kmeans_aligned)[0]


# 4. Print results
print("\n GMM-EM RESULTS ")
print("Converged:", gmm.converged_)
print("Iterations:", gmm.n_iter_)
print("Final log-likelihood:", round(gmm.final_log_likelihood_, 4))

for k in range(2):
    print(f"\nComponent {k + 1}")
    print("Mean:", np.round(gmm.means[k], 4))
    print("Diagonal variance:", np.round(gmm.covariances[k], 4))
    print("Standard deviation:",
          np.round(np.sqrt(gmm.covariances[k]), 4))
    print("Weight:", round(gmm.weights[k], 4))

print("\n K-MEANS RESULTS")
print("Centroids:")
print(np.round(kmeans.cluster_centers_, 4))

print("\nGMM accuracy after label alignment:",
      round(gmm_accuracy * 100, 2), "%")
print("K-means accuracy after label alignment:",
      round(kmeans_accuracy * 100, 2), "%")

print("\nDifferent assignments:", len(different_indices))
for i in different_indices:
    print(
        f"Index {i}: point = {np.round(X[i], 4)}, "
        f"GMM = {gmm_aligned[i]}, K-means = {kmeans_aligned[i]}"
    )


# 5. Helper for covariance ellipses
def draw_ellipse(ax, mean, variance, n_std=2.0, **kwargs):
    width = 2 * n_std * np.sqrt(variance[0])
    height = 2 * n_std * np.sqrt(variance[1])

    ellipse = Ellipse(
        xy=mean,
        width=width,
        height=height,
        angle=0,
        fill=False,
        linewidth=2,
        **kwargs
    )
    ax.add_patch(ellipse)


# 6. Plot true clusters
plt.figure(figsize=(7, 5))
plt.scatter(X1[:, 0], X1[:, 1], label="True Cluster 1", alpha=0.7)
plt.scatter(X2[:, 0], X2[:, 1], label="True Cluster 2", alpha=0.7)
plt.scatter(
    true_means[:, 0], true_means[:, 1],
    marker="x", s=150, linewidths=3, label="True Means"
)
plt.title("True Gaussian Clusters")
plt.xlabel("X1")
plt.ylabel("X2")
plt.legend()
plt.grid(alpha=0.25)
plt.tight_layout()
plt.savefig("01_true_clusters.png", dpi=200)
plt.show()

# 7. Plot unlabeled dataset
plt.figure(figsize=(7, 5))
plt.scatter(X[:, 0], X[:, 1], alpha=0.65)
plt.title("Unlabeled Dataset")
plt.xlabel("X1")
plt.ylabel("X2")
plt.grid(alpha=0.25)
plt.tight_layout()
plt.savefig("02_unlabeled_dataset.png", dpi=200)
plt.show()

# 8. Plot final GMM assignments
plt.figure(figsize=(7, 5))
plt.scatter(
    X[gmm_aligned == 0, 0],
    X[gmm_aligned == 0, 1],
    label="GMM Cluster 1",
    alpha=0.7
)
plt.scatter(
    X[gmm_aligned == 1, 0],
    X[gmm_aligned == 1, 1],
    label="GMM Cluster 2",
    alpha=0.7
)

for k in range(2):
    draw_ellipse(
        plt.gca(),
        gmm.means[k],
        gmm.covariances[k],
        n_std=2,
        linestyle="--",
        label=f"GMM Gaussian {k + 1}"
    )

plt.title("Final GMM-EM Clustering with Gaussian Ellipses")
plt.xlabel("X1")
plt.ylabel("X2")
plt.legend()
plt.grid(alpha=0.25)
plt.tight_layout()
plt.savefig("03_gmm_final.png", dpi=200)
plt.show()

# 9. Log-likelihood plot
plt.figure(figsize=(7, 5))
plt.plot(
    range(1, len(gmm.log_likelihoods) + 1),
    gmm.log_likelihoods,
    marker="o"
)
plt.title("GMM-EM Log-Likelihood vs Iteration")
plt.xlabel("Iteration")
plt.ylabel("Log-Likelihood")
plt.grid(alpha=0.25)
plt.tight_layout()
plt.savefig("04_log_likelihood.png", dpi=200)
plt.show()


# 10. K-means clustering
plt.figure(figsize=(7, 5))
plt.scatter(
    X[kmeans_aligned == 0, 0],
    X[kmeans_aligned == 0, 1],
    label="K-means Cluster 1",
    alpha=0.7
)
plt.scatter(
    X[kmeans_aligned == 1, 0],
    X[kmeans_aligned == 1, 1],
    label="K-means Cluster 2",
    alpha=0.7
)
plt.scatter(
    kmeans.cluster_centers_[:, 0],
    kmeans.cluster_centers_[:, 1],
    marker="x",
    s=150,
    linewidths=3,
    label="K-means Centroids"
)
plt.title("K-means Clustering")
plt.xlabel("X1")
plt.ylabel("X2")
plt.legend()
plt.grid(alpha=0.25)
plt.tight_layout()
plt.savefig("05_kmeans.png", dpi=200)
plt.show()


# 11. Points with different assignments
plt.figure(figsize=(7, 5))
plt.scatter(
    X[gmm_aligned == kmeans_aligned, 0],
    X[gmm_aligned == kmeans_aligned, 1],
    alpha=0.35,
    label="Same assignment"
)

if len(different_indices) > 0:
    plt.scatter(
        X[different_indices, 0],
        X[different_indices, 1],
        marker="x",
        s=180,
        linewidths=3,
        label="Different assignment"
    )

plt.title("GMM vs K-means: Different Assignments")
plt.xlabel("X1")
plt.ylabel("X2")
plt.legend()
plt.grid(alpha=0.25)
plt.tight_layout()
plt.savefig("06_assignment_difference.png", dpi=200)
plt.show()
