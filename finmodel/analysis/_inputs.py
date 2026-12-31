"""Shared numerical validation; rows are observations and columns are assets."""
import numpy as np

def array(values, ndim=None, name="input"):
    data = np.asarray(values, dtype=float)
    if data.size == 0 or not np.all(np.isfinite(data)) or (ndim is not None and data.ndim != ndim):
        raise ValueError(f"{name} must be nonempty, finite, and have dimension {ndim}")
    return data

def positive_integer(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)) or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return value

def constant(values):
    """True when variation is only floating-point noise around one return."""
    return bool(np.ptp(values) <= 1e-14)

def covariance(values):
    cov = array(values, 2, "covariance")
    # Tolerances follow the matrix's own scale: daily covariances can be 1e-6 or less.
    scale = np.linalg.norm(cov)
    if cov.shape[0] != cov.shape[1] or not np.allclose(cov, cov.T, atol=1e-12 * scale):
        raise ValueError("Covariance must be square and symmetric")
    if np.linalg.eigvalsh(cov).min() < -1e-10 * scale:
        raise ValueError("Covariance must be positive semidefinite")
    return cov
