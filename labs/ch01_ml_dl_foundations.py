"""Chapter 1 Micro-Lab: ML/DL Foundations (K-Fold CV, Regularization, Activations).

Run with:
    uv run python labs/ch01_ml_dl_foundations.py
"""

import numpy as np
import torch
import torch.nn.functional as F
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures


def demo_kfold_and_regularization() -> None:
    rng = np.random.default_rng(42)
    X = np.linspace(-1, 1, 30).reshape(-1, 1)
    y = np.sin(np.pi * X.ravel()) + rng.normal(0, 0.2, size=X.shape[0])

    cv = KFold(n_splits=5, shuffle=True, random_state=42)
    print("=== 1. K-Fold CV: Bias-Variance & L2 Regularization ===")
    for deg, alpha in [(1, 0.0), (9, 0.0), (9, 1e-2)]:
        model = make_pipeline(PolynomialFeatures(deg), Ridge(alpha=alpha))
        mse = -cross_val_score(model, X, y, cv=cv, scoring="neg_mean_squared_error").mean()
        r2 = cross_val_score(model, X, y, cv=cv, scoring="r2").mean()
        print(f"  degree={deg}, L2 alpha={alpha:<5} -> 5-Fold Val MSE={mse:.4f}, R²={r2:.4f}")


def demo_activations_and_gradients() -> None:
    print("\n=== 2. Activation Gradients at x = -1.5, 0.0, 2.0 ===")
    xs = torch.tensor([-1.5, 0.0, 2.0], requires_grad=True)
    for name, fn in [
        ("Sigmoid", torch.sigmoid),
        ("ReLU   ", F.relu),
        ("GELU   ", F.gelu),
        ("SiLU   ", F.silu),
    ]:
        x = xs.detach().clone().requires_grad_(True)
        y = fn(x)
        y.sum().backward()
        grads = [round(v, 3) for v in x.grad.tolist()]
        print(f"  {name} -> grad f'(x) = {grads}")


if __name__ == "__main__":
    demo_kfold_and_regularization()
    demo_activations_and_gradients()
