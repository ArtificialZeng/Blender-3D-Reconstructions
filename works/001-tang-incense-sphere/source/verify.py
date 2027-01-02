"""Independent Lagrange formulation using a 6x6 mass matrix, solved with SciPy DOP853."""

import numpy as np, json, scipy.integrate as integ
from math import cos, sin, pi


def mass(theta):
    # World-space axes of all six generalized rotations. Analytic partials via complex steps.
    R = np.eye(3, dtype=theta.dtype)
    axes = np.zeros((3, 6), dtype=theta.dtype)
    M = np.zeros((6, 6), dtype=theta.dtype)
    for k, ax in enumerate((2, 1, 0, 0, 1, 0)):
        axes[:, k] = R[:, ax]
        a, b = (ax + 1) % 3, (ax + 2) % 3
        c, s = np.cos(theta[k]), np.sin(theta[k])
        R[:, a], R[:, b] = c * R[:, a] + s * R[:, b], c * R[:, b] - s * R[:, a]
        if k >= 3:
            mat = ((435, 435, 870), (237, 237, 474), (790, 790, 770))[k - 3]
            W = R.T @ axes
            M += W.T @ np.diag(mat) @ W
    return M, -6 * 9810 * 6 * R[2, 2]


def trajectory(t, D):
    a = min(t / D, 1.0)
    u = 10 * a**3 - 15 * a**4 + 6 * a**5
    du = (30 * a * a - 60 * a**3 + 30 * a**4) / D
    ddu = (60 * a - 180 * a**2 + 120 * a**3) / D**2
    v = pi * u
    return np.array(
        [
            [0.28 * sin(v), v, 0.53 * sin(2 * v)],
            [0.28 * cos(v) * pi * du, pi * du, 1.06 * cos(2 * v) * pi * du],
            [
                0.28 * (cos(v) * pi * ddu - sin(v) * (pi * du) ** 2),
                pi * ddu,
                1.06 * (cos(2 * v) * pi * ddu - 2 * sin(2 * v) * (pi * du) ** 2),
            ],
        ]
    )


def ode(t, y, D):
    th0, w0, acc0 = trajectory(t, D)
    x = np.r_[th0, y[:3]]
    w = np.r_[w0, y[3:]]
    M, U = mass(x)
    # Euler-Lagrange: d/dt(M w) = grad(T-U) - C w
    dMdt = mass(x + 1e-20j * w)[0].imag / 1e-20
    rhs = []
    for d in np.eye(6)[3:]:
        m, u = mass(x + 1e-20j * d)
        rhs.append((0.5 * w @ m @ w - u).imag / 1e-20)
    F = rhs - 1450 * y[3:] - dMdt[3:] @ w - M[3:, :3] @ acc0
    return np.r_[y[3:], np.linalg.solve(M[3:, 3:], F)]


def check():
    raw = json.load(open("series.json"))
    for s in ["3.6", "0.24"]:
        rows = raw[s]
        D = float(s)
        tt = np.arange(len(rows)) / 600
        sol = integ.solve_ivp(
            ode,
            (0, tt[-1]),
            np.zeros(6),
            args=(D,),
            method="DOP853",
            rtol=1e-10,
            atol=1e-11,
            t_eval=tt,
        )
        predicted = np.array(
            [
                np.rad2deg(
                    np.arccos(
                        np.clip(
                            mass(np.r_[trajectory(t, D)[0], y])[1] / (-6 * 9810 * 6), -1, 1
                        )
                    )
                )
                for t, y in zip(tt, sol.y[:3, :].T)
            ]
        )
        err = np.max(abs(predicted - [r["d"] for r in rows]))
        print(
            s,
            "seconds; DOP853 peak deg",
            predicted.max(),
            "max abs discrepancy deg",
            err,
            flush=True,
        )
        assert err < 0.001


if __name__ == "__main__":
    check()
