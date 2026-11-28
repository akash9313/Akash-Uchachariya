import os
import torch
import torch.nn as nn
import matplotlib.pyplot as plt
from torchvision import datasets, transforms
from torch.utils.data import DataLoader

# ------------------------- 1. Configuration -------------------------

BATCH_SIZE = 64
HIDDEN_UNITS = 256
LEARNING_RATE = 0.01
EPOCHS = 10
GIBBS_STEPS = 1          # CD-1
NUM_GENERATED = 64
OUTPUT_DIR = "rbm_outputs"

os.makedirs(OUTPUT_DIR, exist_ok=True)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("Using device:", device)


# ------------------------- 2. Load MNIST ----------------------------

# MNIST images are converted to tensors in the range [0, 1].
transform = transforms.ToTensor()

train_dataset = datasets.MNIST(
    root="./data",
    train=True,
    download=True,
    transform=transform
)

test_dataset = datasets.MNIST(
    root="./data",
    train=False,
    download=True,
    transform=transform
)

train_loader = DataLoader(
    train_dataset,
    batch_size=BATCH_SIZE,
    shuffle=True,
    drop_last=True
)

test_loader = DataLoader(
    test_dataset,
    batch_size=BATCH_SIZE,
    shuffle=False
)

VISIBLE_UNITS = 28 * 28


# ------------------------- 3. Define RBM ----------------------------

class RBM(nn.Module):
    """
    Restricted Boltzmann Machine:
      - visible layer: 784 units (28 x 28 image pixels)
      - hidden layer: 256 latent feature units
      - connections only between visible and hidden layers
    """

    def __init__(self, n_visible, n_hidden):
        super().__init__()

        self.W = nn.Parameter(
            torch.randn(n_visible, n_hidden) * 0.01
        )
        self.visible_bias = nn.Parameter(torch.zeros(n_visible))
        self.hidden_bias = nn.Parameter(torch.zeros(n_hidden))

    def sample_hidden(self, visible):
        """Sample hidden binary units given visible units."""
        hidden_probability = torch.sigmoid(
            torch.matmul(visible, self.W) + self.hidden_bias
        )
        hidden_sample = torch.bernoulli(hidden_probability)
        return hidden_probability, hidden_sample

    def sample_visible(self, hidden):
        """Sample visible binary units given hidden units."""
        visible_probability = torch.sigmoid(
            torch.matmul(hidden, self.W.t()) + self.visible_bias
        )
        visible_sample = torch.bernoulli(visible_probability)
        return visible_probability, visible_sample

    def contrastive_divergence(self, visible, k=1):
        """
        One CD-k update estimate:
        1. Positive phase: sample hidden units from real data.
        2. Negative phase: alternate hidden/visible Gibbs sampling.
        3. Return positive and negative statistics.
        """
        positive_hidden_probability, positive_hidden_sample = (
            self.sample_hidden(visible)
        )

        visible_sample = visible

        for _ in range(k):
            _, hidden_sample = self.sample_hidden(visible_sample)
            negative_visible_probability, visible_sample = (
                self.sample_visible(hidden_sample)
            )
            negative_hidden_probability, _ = self.sample_hidden(
                visible_sample
            )

        return (
            positive_hidden_probability,
            visible,
            negative_hidden_probability,
            visible_sample
        )

    @torch.no_grad()
    def generate(self, number_of_images, gibbs_steps=100):
        """
        Generate samples by starting from random binary visible states
        and running Gibbs sampling.
        """
        visible = torch.bernoulli(
            torch.full(
                (number_of_images, VISIBLE_UNITS),
                0.5,
                device=device
            )
        )

        for _ in range(gibbs_steps):
            _, hidden = self.sample_hidden(visible)
            _, visible = self.sample_visible(hidden)

        return visible


# ------------------------- 4. Initialize model ----------------------

rbm = RBM(VISIBLE_UNITS, HIDDEN_UNITS).to(device)


# ------------------------- 5. Train using CD-k ----------------------

def train_rbm(model, loader, epochs, learning_rate, k):
    epoch_losses = []

    for epoch in range(epochs):
        total_error = 0.0
        total_batches = 0

        for images, _ in loader:
            # Flatten 28 x 28 images into 784 visible units.
            images = images.view(images.size(0), -1).to(device)

            # Bernoulli sampling converts grayscale pixels into binary
            # visible states, as required by this Bernoulli RBM.
            visible_data = torch.bernoulli(images)

            (
                positive_hidden_probability,
                positive_visible,
                negative_hidden_probability,
                negative_visible
            ) = model.contrastive_divergence(visible_data, k=k)

            batch_size = visible_data.size(0)

            # CD-k parameter updates.
            with torch.no_grad():
                positive_association = torch.matmul(
                    positive_visible.t(),
                    positive_hidden_probability
                )
                negative_association = torch.matmul(
                    negative_visible.t(),
                    negative_hidden_probability
                )

                model.W += learning_rate * (
                    positive_association - negative_association
                ) / batch_size

                model.visible_bias += learning_rate * torch.mean(
                    positive_visible - negative_visible, dim=0
                )

                model.hidden_bias += learning_rate * torch.mean(
                    positive_hidden_probability - negative_hidden_probability,
                    dim=0
                )

            # Reconstruction error is used as a simple monitoring value.
            batch_error = torch.mean(
                (visible_data - negative_visible) ** 2
            ).item()

            total_error += batch_error
            total_batches += 1

        average_error = total_error / total_batches
        epoch_losses.append(average_error)

        print(
            f"Epoch [{epoch + 1}/{epochs}] "
            f"Reconstruction Error: {average_error:.6f}"
        )

    return epoch_losses


losses = train_rbm(
    rbm,
    train_loader,
    EPOCHS,
    LEARNING_RATE,
    GIBBS_STEPS
)


# ------------------------- 6. Plot training loss --------------------

plt.figure(figsize=(8, 5))
plt.plot(range(1, EPOCHS + 1), losses, marker="o")
plt.title("RBM Training Reconstruction Error")
plt.xlabel("Epoch")
plt.ylabel("Mean Squared Reconstruction Error")
plt.grid(True)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "training_loss.png"))
plt.show()


# ------------------------- 7. Display original images ---------------

images, labels = next(iter(test_loader))
original_images = images[:16].view(-1, VISIBLE_UNITS).to(device)
binary_images = torch.bernoulli(original_images)

fig, axes = plt.subplots(4, 4, figsize=(6, 6))
for i, ax in enumerate(axes.flat):
    ax.imshow(images[i].squeeze().numpy(), cmap="gray")
    ax.set_title(f"Label: {labels[i].item()}")
    ax.axis("off")

fig.suptitle("Original MNIST Images")
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "original_images.png"))
plt.show()


# ------------------------- 8. Reconstruct images --------------------

with torch.no_grad():
    hidden_probability, hidden_sample = rbm.sample_hidden(binary_images)
    reconstructed_probability, reconstructed_sample = (
        rbm.sample_visible(hidden_probability)
    )

fig, axes = plt.subplots(2, 8, figsize=(12, 4))
for i in range(8):
    axes[0, i].imshow(
        binary_images[i].cpu().view(28, 28).numpy(),
        cmap="gray"
    )
    axes[0, i].set_title("Original")
    axes[0, i].axis("off")

    axes[1, i].imshow(
        reconstructed_probability[i].cpu().view(28, 28).numpy(),
        cmap="gray"
    )
    axes[1, i].set_title("Reconstructed")
    axes[1, i].axis("off")

fig.suptitle("Original vs RBM Reconstruction")
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "reconstructions.png"))
plt.show()


# ------------------------- 9. Generate new images -------------------

generated_images = rbm.generate(
    number_of_images=NUM_GENERATED,
    gibbs_steps=100
)

fig, axes = plt.subplots(8, 8, figsize=(8, 8))
for i, ax in enumerate(axes.flat):
    ax.imshow(
        generated_images[i].cpu().view(28, 28).numpy(),
        cmap="gray"
    )
    ax.axis("off")

fig.suptitle("New Images Generated by the Trained RBM")
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "generated_digits.png"))
plt.show()


# ------------------------- 10. Save trained model -------------------

torch.save(
    {
        "model_state_dict": rbm.state_dict(),
        "visible_units": VISIBLE_UNITS,
        "hidden_units": HIDDEN_UNITS,
        "epochs": EPOCHS,
        "learning_rate": LEARNING_RATE,
        "gibbs_steps": GIBBS_STEPS
    },
    os.path.join(OUTPUT_DIR, "mnist_rbm.pth")
)

print("\nTraining and generation completed.")
print("Saved outputs in:", OUTPUT_DIR)
print("Files: training_loss.png, original_images.png,")
print("       reconstructions.png, generated_digits.png, mnist_rbm.pth")
