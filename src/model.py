"""Студенттің қорытынды бағасын болжайтын модель.
Сыртқы кітапханасыз (тек Python stdlib): сызықтық регрессия өз қолымызбен жазылған.
"""
import random

FEATURES = [
    # key, атауы, min, max, әдепкі, өлшем
    ("attendance", "Сабаққа қатысу", 0, 100, 85, "%"),
    ("study_hours", "Апталық өздік дайындық", 0, 40, 10, "сағ"),
    ("prev_score", "Алдыңғы семестр орташа балы", 0, 100, 70, "балл"),
    ("homework", "Үй тапсырмаларын орындау", 0, 100, 80, "%"),
    ("midterm", "Аралық бақылау (midterm)", 0, 100, 70, "балл"),
]
KEYS = [f[0] for f in FEATURES]

GRADE_SCALE = [
    (95, "A", 4.0, "Өте жақсы"), (90, "A-", 3.67, "Өте жақсы"),
    (85, "B+", 3.33, "Жақсы"), (80, "B", 3.0, "Жақсы"), (75, "B-", 2.67, "Жақсы"),
    (70, "C+", 2.33, "Қанағаттанарлық"), (65, "C", 2.0, "Қанағаттанарлық"),
    (60, "C-", 1.67, "Қанағаттанарлық"), (55, "D+", 1.33, "Қанағаттанарлық"),
    (50, "D", 1.0, "Қанағаттанарлық"), (0, "F", 0.0, "Қанағаттанарсыз"),
]


def to_grade(score):
    for lim, letter, gpa, text in GRADE_SCALE:
        if score >= lim:
            return {"letter": letter, "gpa": gpa, "text": text}


def generate_data(n=800, seed=42):
    """Оқу үшін синтетикалық студент деректері."""
    rnd = random.Random(seed)
    clip = lambda v, a, b: max(a, min(b, v))
    rows = []
    for _ in range(n):
        ability = rnd.gauss(0, 1)  # студенттің жасырын қабілеті
        prev = clip(70 + 12 * ability + rnd.gauss(0, 5), 20, 100)
        att = clip(82 + 8 * ability + rnd.gauss(0, 10), 20, 100)
        hw = clip(78 + 9 * ability + rnd.gauss(0, 10), 10, 100)
        study = clip(10 + 3 * ability + rnd.gauss(0, 4), 0, 40)
        mid = clip(0.6 * prev + 0.1 * att + 0.1 * hw + 15 + rnd.gauss(0, 7), 10, 100)
        final = (0.28 * mid + 0.22 * prev + 0.14 * hw + 0.12 * att
                 + 0.6 * min(study, 25) + 6 + rnd.gauss(0, 3.5))
        rows.append(([att, study, prev, hw, mid], clip(final, 0, 100)))
    return rows


def _solve(A, b):
    """Гаусс әдісімен A x = b шешу."""
    n = len(A)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            for k in range(c, n + 1):
                M[r][k] -= f * M[c][k]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (M[i][n] - sum(M[i][j] * x[j] for j in range(i + 1, n))) / M[i][i]
    return x


class LinearModel:
    def fit(self, X, y, ridge=1e-6):
        Xb = [[1.0] + r for r in X]
        m = len(Xb[0])
        A = [[sum(r[i] * r[j] for r in Xb) + (ridge if i == j else 0) for j in range(m)] for i in range(m)]
        b = [sum(r[i] * t for r, t in zip(Xb, y)) for i in range(m)]
        w = _solve(A, b)
        self.bias, self.w = w[0], w[1:]
        self.means = [sum(r[i] for r in X) / len(X) for i in range(len(X[0]))]
        return self

    def predict(self, x):
        return self.bias + sum(a * b for a, b in zip(self.w, x))


def metrics(model, X, y):
    pred = [model.predict(x) for x in X]
    mean = sum(y) / len(y)
    ss_res = sum((p - t) ** 2 for p, t in zip(pred, y))
    ss_tot = sum((t - mean) ** 2 for t in y)
    mae = sum(abs(p - t) for p, t in zip(pred, y)) / len(y)
    return {"r2": 1 - ss_res / ss_tot, "mae": mae, "rmse": (ss_res / len(y)) ** 0.5}


def train():
    data = generate_data()
    split = int(len(data) * 0.8)
    tr, te = data[:split], data[split:]
    model = LinearModel().fit([r[0] for r in tr], [r[1] for r in tr])
    m = metrics(model, [r[0] for r in te], [r[1] for r in te])
    m.update(train_size=len(tr), test_size=len(te))
    return model, m


def explain(model, x):
    """Әр фактордың орташа студентпен салыстырғандағы әсері (балмен)."""
    out = []
    for (key, name, lo, hi, _d, unit), w, mean, v in zip(FEATURES, model.w, model.means, x):
        out.append({"key": key, "name": name, "value": v, "unit": unit,
                    "impact": round(w * (v - mean), 2)})
    return out


TIPS = {
    "attendance": "Сабаққа қатысуды арттырыңыз — әрбір сабақ қорытынды баллға әсер етеді.",
    "study_hours": "Өздік дайындыққа аптасына кемінде 10–15 сағат бөліңіз.",
    "prev_score": "Алдыңғы семестрдегі олқылықтарды қайталап, негізгі тақырыптарды бекітіңіз.",
    "homework": "Үй тапсырмаларын уақытында тапсырыңыз — бұл оңай балл.",
    "midterm": "Аралық бақылау нәтижесі маңызды: қателермен жұмыс жасап, мұғалімнен кеңес алыңыз.",
}


def predict_all(model, values):
    score = max(0.0, min(100.0, model.predict(values)))
    factors = explain(model, values)
    weak = sorted(factors, key=lambda f: f["impact"])[:2]
    tips = [TIPS[f["key"]] for f in weak if f["impact"] < 0]
    if not tips:
        tips = ["Тамаша нәтиже! Қазіргі қарқынды сақтаңыз."]
    return {"score": round(score, 1), "grade": to_grade(score),
            "factors": factors, "tips": tips,
            "risk": score < 50}
