"""`heuristic` (T3.1): class H* of protocol 4.10, whose table gives every formula below and its source. Per SKU:
base-stock ordering, (s,S) through the EOQ reorder gap, newsvendor critical ratios, an outdating-adjusted
inventory position, and markdowns triggered by expiring stock (after Fadda et al. 2024, fadda2024jointdiscount).
Sales are corrected for the price they were sold at, a sold-out day counts as demand of at least its sales, and
a perishable is stocked, at the base price that pays best, only if one case is expected to pay (D-0268).

THETA is all a tuning attempt may change (4.10); it is attempt 0 as first committed. The formulas and the
constants below it are the class. Observation fields only (env_spec 10); the state is the days observed so far
and yesterday's estimate, and it starts empty each episode. D-0253 and D-0268 record how 4.10 is read."""
import numpy as np
from scipy.special import gammainc, pdtr, pdtrc

from experiments.arms.basestock import LIST, MIN_DAYS, Z, critical_ratio
from storegym.assign import DEFAULTS

THETA = {
    "dz": (0.0, 0.0, 0.0),   # safety-factor offset by class: short, medium, non-perishable
    "m_cap": 1.0,            # perishable cap on S, in expected sales over lead time plus shelf life
    "m_Q": (0.0, 1.0),       # reorder-gap multiplier: perishable, non-perishable; 0 is pure base-stock
    "D": (2, 1, 0),          # markdown depth of expiry bands 1 to 3, in grid steps
    "m_psi": 1.0,            # markdown threshold multiplier
    "overstock": None,       # (m_O, D_O), or None: off
    "b": 0,                  # base price offset from list, in grid steps
    "weekday": True,         # weekday factors
    "w": None,               # stocked days the estimate uses, or None: H
}
RANGES = {  # protocol 4.10's; a value outside them is not in the class
    "dz": lambda v, H: len(v) == 3 and all(-2 <= x <= 2 for x in v),
    "m_cap": lambda v, H: 0.5 <= v <= 2,
    "m_Q": lambda v, H: len(v) == 2 and all(0 <= x <= 2 for x in v),
    "D": lambda v, H: len(v) == 3 and all(x in range(6) for x in v) and list(v) == sorted(v, reverse=True),
    "m_psi": lambda v, H: 0.25 <= v <= 4,
    "overstock": lambda v, H: v is None or (1 <= v[0] <= 30 and v[1] in (1, 2, 3)),
    "b": lambda v, H: v in range(-2, 3),
    "weekday": lambda v, H: v in (True, False),
    "w": lambda v, H: v is None or v in range(14, H + 1),
}
SHORT = DEFAULTS["shelf_days"]["short"][1]  # the short class's longest book life (P35), as the runner splits it
MULT = np.array([0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2])  # the price grid (env_spec 6)
LIFT_CAP = 8.0                                              # Lambda_max (P25)
LOOK = 2.0  # a dropped SKU gets its second look only if a case would pay at this many times its last estimate


def lift(mult, b):
    """Demand at a price multiplier over demand at list, at the book elasticity -b (env_spec 5.1, 11)."""
    return np.minimum(mult ** -b, LIFT_CAP)


def expected_sales(n, mean):
    """E[min(n, X)], X Poisson: what one case of n units sells in its life."""
    return n * pdtrc(n, mean) + mean * pdtr(n - 1, mean)


def at_least(sold, mean):
    """E[X | X >= sold], X Poisson, sold >= 1: the demand of a day that sold out at `sold` units."""
    tail = gammainc(sold, mean)                                             # P(X >= sold)
    return np.divide(mean * gammainc(sold - 1, mean), tail, out=sold.copy(), where=tail > 1e-300)


def best_case(rate, top, obs):
    """The allowed price index at or below `top` at which one case earns most over its shelf life, and what it earns."""
    p, c, n = (obs[k][:, None] for k in ("list_price", "unit_cost", "case_pack"))
    sold = expected_sales(n, (rate * obs["shelf_life"])[:, None] * lift(MULT, p / (p - c)))
    earns = p * MULT * sold - n * c - obs["disposal_rate"][0] * c * (n - sold) - obs["order_fee"][0]
    earns = np.where((np.arange(8) >= obs["price_range"][:, :1]) & (np.arange(8) <= top[:, None]), earns, -np.inf)
    return earns.argmax(axis=1), earns.max(axis=1)


def levels(mu, sd, ahead, obs, theta):
    """Reorder point s and order-up-to level S. `ahead` is the sum of the weekday factors over the next L + 1 days."""
    L, life, cost, rate = obs["lead_time"], obs["shelf_life"], obs["unit_cost"], obs["holding_rate"][0]
    cr = critical_ratio(obs["list_price"], cost, rate, obs["disposal_rate"][0], life)
    cls = np.where(life == 0, 2, np.where(life <= SHORT, 0, 1))
    z = np.array([Z(float(c)) for c in cr]) + np.asarray(theta["dz"])[cls]
    s = mu * ahead + z * sd * np.sqrt(L + 1)
    eoq = np.sqrt(2 * obs["order_fee"][0] * mu / (rate * cost / 365))
    q = np.where(life > 0, theta["m_Q"][0] * np.minimum(eoq, mu * life), theta["m_Q"][1] * eoq)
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
    past, rate = None, None
    profile = np.ones((observation_space["category"].shape[1], 7))            # weekday factors by department

    def act(obs):
        nonlocal past, rate, profile
        L, life, today = obs["lead_time"], obs["shelf_life"], int(np.argmax(obs["weekday"]))
        lo, hi = obs["price_range"].T
        b = obs["list_price"] / (obs["list_price"] - obs["unit_cost"])

        # the last w days on which each SKU had stock to sell: the history on day 0, then yesterday, remembered
        new = np.stack([obs[k] for k in ("sales_hist", "price_hist", "soldout_hist")])
        past = new if past is None else np.concatenate([past, new[:, :, -1:]], axis=2)
        sold, charged, out = past[0], lift(past[1], b[:, None]), past[2] == 1
        stocked = ~out | (sold > 0)
        days = stocked & (np.cumsum(stocked[:, ::-1], axis=1)[:, ::-1] <= (theta["w"] or H))
        n = np.maximum(days.sum(axis=1), 1)

        # demand at list on those days, a sold-out one read as at least its sales at yesterday's estimate
        on = np.eye(7)[(today + np.arange(-out.shape[1], 0)) % 7]             # the weekday of each day
        if rate is None:
            rate = (sold / charged * days).sum(axis=1) / n
        expected = rate[:, None] * (obs["category"] @ profile @ on.T) * charged
        sales = np.where(out, at_least(np.maximum(sold, 1), expected), sold) / charged * days
        mean = sales.sum(axis=1) / n
        if theta["weekday"]:
            due = obs["category"].T @ (mean[:, None] * (days @ on))
            profile = np.divide(obs["category"].T @ sales @ on, due, out=profile.copy(), where=due > 0)
        omega = obs["category"] @ profile
        off = (sales - mean[:, None] * (omega @ on.T)) * days                 # around the weekday means
        rate, spread = np.maximum(mean, 1 / (2 * H)), np.sqrt((off ** 2).sum(axis=1) / np.maximum(n - 1, 1))

        # the base price, and whether a case of a perishable pays there. A dropped SKU gets a second look when none
        # of its H days of history had stock
        top = np.clip(LIST + theta["b"], lo, hi).astype(int)
        best, earns = best_case(rate, top, obs)
        base = np.where(life > 0, best, top)
        look = ~stocked[:, -H:].any(axis=1) & (best_case(LOOK * rate, top, obs)[1] > 0)
        wanted = (life == 0) | (earns > 0) | look
        up = lift(MULT[base], b)
        mu = rate * up
        sd = np.maximum(spread * up, np.sqrt(mu))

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
        order = np.where(wanted & (net <= s) & (net < S), np.minimum(cases, q_max), 0)

        price = base
        for k, depth in enumerate(theta["D"], 1):
            price = np.where(expiring(k) > theta["m_psi"] * mu * k, np.minimum(price, base - depth), price)
        if theta["overstock"]:
            m_O, D_O = theta["overstock"]
            price = np.where(ip > S + m_O * mu, np.minimum(price, base - D_O), price)
        return {"price": np.clip(price, lo, hi).astype(np.int64), "order": order.astype(np.int64)}

    return act
