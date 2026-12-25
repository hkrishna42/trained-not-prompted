"""`heuristic` (T3.1): class H* of protocol 4.10, whose table gives every formula below and its source. Per SKU:
base-stock ordering, (s,S) through the EOQ reorder gap, newsvendor critical ratios, an outdating-adjusted
inventory position, and markdowns triggered by expiring stock (after Fadda et al. 2024, fadda2024jointdiscount).

THETA is all a tuning attempt may change (4.10); it is attempt 0 as first committed. The formulas are the
class. Observation fields only (env_spec 10); the state is the last estimate, which starts empty each episode.
D-0253 records how 4.10 is read where its text leaves a choice."""
import numpy as np

from experiments.arms.basestock import LIST, MIN_DAYS, Z, critical_ratio
from storegym.assign import DEFAULTS

THETA = {
    "dz": (0.0, 0.0, 0.0),   # safety-factor offset by class: short, medium, non-perishable
    "m_cap": 1.0,            # perishable cap on S, in expected sales over lead time plus shelf life
    "m_Q": 1.0,              # reorder-gap multiplier; 0 is pure base-stock
    "D": (2, 1),             # markdown depth of expiry bands 1..K, in grid steps; K is its length
    "m_psi": 1.0,            # markdown threshold multiplier
    "overstock": None,       # (m_O, D_O), or None: off
    "b": 0,                  # base price offset from list, in grid steps
    "weekday": True,         # weekday factors
    "w": None,               # estimation window in days, or None: all H days of history
}
RANGES = {  # protocol 4.10's; a value outside them is not in the class
    "dz": lambda v, H: len(v) == 3 and all(-2 <= x <= 2 for x in v),
    "m_cap": lambda v, H: 0.5 <= v <= 2,
    "m_Q": lambda v, H: 0 <= v <= 2,
    "D": lambda v, H: len(v) in (2, 3) and all(x in range(6) for x in v) and list(v) == sorted(v, reverse=True),
    "m_psi": lambda v, H: 0.25 <= v <= 4,
    "overstock": lambda v, H: v is None or (1 <= v[0] <= 30 and v[1] in (1, 2, 3)),
    "b": lambda v, H: v in range(-2, 3),
    "weekday": lambda v, H: v in (True, False),
    "w": lambda v, H: v is None or v in range(14, H + 1),
}
SHORT = DEFAULTS["shelf_days"]["short"][1]  # the short class's longest book life (P35), as the runner splits it


def levels(mu, sd, ahead, obs, theta):
    """Reorder point s and order-up-to level S. `ahead` is the sum of the weekday factors over the next L + 1 days."""
    L, life, cost, rate = obs["lead_time"], obs["shelf_life"], obs["unit_cost"], obs["holding_rate"][0]
    cr = critical_ratio(obs["list_price"], cost, rate, obs["disposal_rate"][0], life)
    cls = np.where(life == 0, 2, np.where(life <= SHORT, 0, 1))
    z = np.array([Z(float(c)) for c in cr]) + np.asarray(theta["dz"])[cls]
    s = mu * ahead + z * sd * np.sqrt(L + 1)
    eoq = np.sqrt(2 * obs["order_fee"][0] * mu / (rate * cost / 365))
    q = theta["m_Q"] * np.where(life > 0, np.minimum(eoq, mu * life), eoq)
    cap = np.where(life > 0, theta["m_cap"] * mu * (L + life), np.inf)
    return s, np.maximum(s, np.minimum(s + q, cap))


def make(observation_space, action_space, seed, theta=THETA):
    H = observation_space["sales_hist"].shape[1]
    if H < MIN_DAYS:
        raise ValueError(f"class H* needs H >= 7 days of history, got {H} (protocol 4.10)")
    bad = [k for k in sorted({*theta, *RANGES}) if k not in theta or k not in RANGES or not RANGES[k](theta[k], H)]
    if bad:
        raise ValueError(f"theta outside protocol 4.10's ranges: {bad}")
    n_sku, q_max = len(action_space["order"].nvec), int(action_space["order"].nvec[0]) - 1
    base, recent = LIST + theta["b"], np.arange(H) >= H - (theta["w"] or H)
    mu, sd, omega = np.zeros(n_sku), np.zeros(n_sku), np.ones((n_sku, 7))

    def act(obs):
        nonlocal mu, sd, omega
        L, life, today = obs["lead_time"], obs["shelf_life"], int(np.argmax(obs["weekday"]))

        # the estimate: in-stock days of the last w, else of all H, else the last estimate stands
        in_stock = obs["soldout_hist"] == 0
        days = in_stock & recent
        days = np.where(days.sum(axis=1, keepdims=True) < MIN_DAYS, in_stock, days)
        n, sales = days.sum(axis=1), obs["sales_hist"] * days
        fresh, mean = n >= MIN_DAYS, sales.sum(axis=1) / np.maximum(n, 1)
        var = ((sales - mean[:, None]) ** 2 * days).sum(axis=1) / np.maximum(n - 1, 1)
        mu, sd = np.where(fresh, mean, mu), np.where(fresh, np.sqrt(np.maximum(var, mean)), sd)
        if theta["weekday"]:
            on = np.eye(7)[(today - H + np.arange(H)) % 7]                    # the weekday of each history column
            count = days @ on
            omega = np.divide(sales @ on, count * mean[:, None], out=omega.copy(),
                              where=fresh[:, None] & (count > 0) & (mean[:, None] > 0))
        h = np.arange(int(L.max()) + 1)
        ahead = (omega[:, (today + h) % 7] * (h <= L[:, None])).sum(axis=1)
        s, S = levels(mu, sd, ahead, obs, theta)

        left = life[:, None] - np.arange(obs["on_hand"].shape[1])             # days of sale left by age, today included

        def expiring(k):
            return (obs["on_hand"] * ((life[:, None] > 0) & (left <= k))).sum(axis=1)

        ip = obs["on_hand"].sum(axis=1) + obs["pipeline"].sum(axis=1)
        outdating = np.zeros(n_sku)
        for k in range(1, int(L.max()) + 2):
            outdating = np.where(k <= np.minimum(L + 1, life), np.maximum(outdating, expiring(k) - mu * k), outdating)
        net = ip - outdating
        cases = np.ceil(np.round((S - net) / obs["case_pack"], 9))            # 27.000000000000004 / 3 is 9 cases
        order = np.where((net <= s) & (net < S), np.minimum(cases, q_max), 0)

        price = np.full(n_sku, base)
        for k, depth in enumerate(theta["D"], 1):
            price = np.where(expiring(k) > theta["m_psi"] * mu * k, np.minimum(price, base - depth), price)
        if theta["overstock"]:
            m_O, D_O = theta["overstock"]
            price = np.where(ip > S + m_O * mu, np.minimum(price, base - D_O), price)
        lo, hi = obs["price_range"].T
        return {"price": np.clip(price, lo, hi).astype(np.int64), "order": order.astype(np.int64)}

    return act
