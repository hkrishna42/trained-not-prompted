"""Class H* once more, one SKU and one day at a time, written from the amended text of protocol 4.10 (D-0261,
docs/review_responses/T3.1-4.10-amendment.md) and sharing no code with experiments/arms/heuristic.py.
test_heuristic.py compares the two on random worlds. Not a test module: pytest does not collect it."""
import math
import statistics
from collections import Counter, defaultdict

Z = statistics.NormalDist().inv_cdf
GRID = (0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2)


def expected_sales(n, mean):
    """E[min(n, X)] for X Poisson, by summing its probabilities."""
    pmf, total = math.exp(-mean), 0.0
    for x in range(n):
        total += (n - x) * pmf
        pmf *= mean / (x + 1)
    return n - total


class Plain:
    def __init__(self, theta):
        self.th, self.sku, self.profile, self.seen = theta, defaultdict(dict), {}, Counter()

    def __call__(self, o):
        N, H = len(o["list_price"]), len(o["sales_hist"][0])
        today, th = [int(v) for v in o["weekday"]].index(1), self.th
        wd = [(today - (H - j)) % 7 for j in range(H)]
        kept = {}
        for i in range(N):                                                  # estimation days and the rate at list
            m, p, c = self.sku[i], float(o["list_price"][i]), float(o["unit_cost"][i])
            m["b"] = p / (p - c)
            stock = [j for j in range(H) if o["soldout_hist"][i][j] == 0]
            days = [j for j in stock if j >= H - (th["w"] or H)]
            if len(days) < 7:
                self.seen["widened"] += len(days) < len(stock)
                days = stock
            if not stock:
                m["look"] = True
            m["fresh"] = len(days) >= 7
            if m["fresh"]:
                m["look"] = False
                x = {j: float(o["sales_hist"][i][j]) / self.lift(float(o["price_hist"][i][j]), m["b"]) for j in days}
                kept[i] = x, sum(x.values()) / len(x)
                m["rate"] = max(kept[i][1], 1 / (2 * H))
            else:
                self.seen["carried"] += 1
        dept = [[int(v) for v in o["category"][i]].index(1) for i in range(N)]
        if th["weekday"]:
            for g in set(dept):
                for v in range(7):
                    pairs = [(x[j], mean) for i, (x, mean) in kept.items() if dept[i] == g for j in x if wd[j] == v]
                    due = sum(mean for _, mean in pairs)
                    if due > 0:
                        self.profile[g, v] = sum(s for s, _ in pairs) / due
        for i, (x, mean) in kept.items():
            res = [s - mean * self.profile.get((dept[i], wd[j]), 1.0) for j, s in x.items()]
            self.sku[i]["spread"] = math.sqrt(sum(r * r for r in res) / (len(res) - 1))
        out = [self.decide(o, i, [self.profile.get((dept[i], (today + h) % 7), 1.0) for h in range(400)]) for i in range(N)]
        return [a for a, _ in out], [q for _, q in out]

    @staticmethod
    def lift(mult, b):
        return min(mult ** -b, 8.0)

    def case(self, o, i, rate):
        """The base index and what one case earns there; None for a non-perishable, which has no case rule."""
        lo, hi = (int(v) for v in o["price_range"][i])
        top, life = min(max(5 + self.th["b"], lo), hi), int(o["shelf_life"][i])
        if life == 0:
            return top, None
        n, p, c = int(o["case_pack"][i]), float(o["list_price"][i]), float(o["unit_cost"][i])
        best = None
        for j in range(lo, top + 1):
            sold = expected_sales(n, rate * life * self.lift(GRID[j], self.sku[i]["b"]))
            earns = p * GRID[j] * sold - n * c - float(o["disposal_rate"][0]) * c * (n - sold) - float(o["order_fee"][0])
            if best is None or earns >= best[1]:
                best = j, earns
        return best

    def decide(self, o, i, omega):
        th, m = self.th, self.sku[i]
        L, SL, n = int(o["lead_time"][i]), int(o["shelf_life"][i]), float(o["case_pack"][i])
        c, r, d = float(o["unit_cost"][i]), float(o["holding_rate"][0]), float(o["disposal_rate"][0])
        base, earns = self.case(o, i, m["rate"])
        up = self.lift(GRID[base], m["b"])
        mu, sd = m["rate"] * up, max(m["spread"] * up, math.sqrt(m["rate"] * up))
        g = 1 / m["b"]
        cr = g / (g + (0 if SL == 0 else (1 - g) * (1 + d) / SL) + r * (1 - g) / 365)
        s = mu * sum(omega[: L + 1]) + (Z(cr) + th["dz"][2 if SL == 0 else 0 if SL <= 7 else 1]) * sd * math.sqrt(L + 1)
        eoq = math.sqrt(2 * float(o["order_fee"][0]) * mu / (r * c / 365))
        if SL == 0:
            S = s + th["m_Q"][1] * eoq
        else:
            S = max(s, min(s + th["m_Q"][0] * min(eoq, mu * SL), th["m_cap"] * mu * (L + SL)))
        shelf = [float(v) for v in o["on_hand"][i]]

        def expiring(k):
            return sum(u for age, u in enumerate(shelf) if SL - age <= k) if SL else 0.0

        ip = sum(shelf) + float(sum(o["pipeline"][i]))
        net = ip - max([0.0] + [expiring(k) - mu * k for k in range(1, min(L + 1, SL) + 1)])
        pays = earns is None or earns > 0
        look = not pays and m["look"] and self.case(o, i, 2 * m["rate"])[1] > 0
        cases = 0
        if (pays or look) and net <= s and net < S:
            while net + cases * n < S - 1e-9:
                cases += 1
        index = [base] + [base - D for k, D in enumerate(th["D"], 1) if expiring(k) > th["m_psi"] * mu * k]
        if th["overstock"] and ip > S + th["overstock"][0] * mu:
            index.append(base - th["overstock"][1])
        self.seen.update(sku_days=1, dropped=not pays, looked=look and cases > 0, ordered=cases > 0, below_list=base < 5,
                         marked_down=len(index) > 1)
        lo, hi = (int(v) for v in o["price_range"][i])
        return min(max(min(index), lo), hi), cases
