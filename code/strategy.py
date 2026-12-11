"""Strategy паттерні: баға болжаудың алгоритмін жұмыс кезінде ауыстыруға болады.

    GradePredictor (Context) ──has──> PredictionStrategy (интерфейс)
                                         ▲            ▲              ▲
                          LinearRegressionStrategy  WeightedAverageStrategy  ConservativeStrategy
"""
import os
import sys
from abc import ABC, abstractmethod

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import model as M  # noqa: E402  (src/model.py: LinearModel, train)

KEYS = M.KEYS  # attendance, study_hours, prev_score, homework, midterm


def _clamp(v, lo=0.0, hi=100.0):
    return max(lo, min(hi, v))


class PredictionStrategy(ABC):
    """Интерфейс: барлық алгоритм бір ғана әдісті орындайды."""
    name = "base"

    @abstractmethod
    def predict(self, values: dict) -> float:
        ...


class LinearRegressionStrategy(PredictionStrategy):
    """Машиналық оқыту: оқытылған сызықтық регрессия."""
    name = "linear_regression"

    def __init__(self, model=None):
        self.model = model or M.train()[0]

    def predict(self, values):
        return self.model.predict([values[k] for k in KEYS])


class WeightedAverageStrategy(PredictionStrategy):
    """Қарапайым ережелік әдіс: көрсеткіштердің салмақты орташасы."""
    name = "weighted_average"
    WEIGHTS = {"midterm": 0.35, "prev_score": 0.25, "homework": 0.2, "attendance": 0.2}

    def predict(self, values):
        return sum(values[k] * w for k, w in self.WEIGHTS.items())


class ConservativeStrategy(PredictionStrategy):
    """Сақ әдіс: салмақты орташадан қатысу төмен болса айыппұл алады."""
    name = "conservative"

    def __init__(self, base=None):
        self.base = base or WeightedAverageStrategy()

    def predict(self, values):
        score = self.base.predict(values)
        if values["attendance"] < 60:
            score -= 5
        if values["study_hours"] < 3:
            score -= 3
        return score


class GradePredictor:
    """Context: стратегияны біледі, бірақ оның ішін білмейді."""

    def __init__(self, strategy: PredictionStrategy):
        self._strategy = strategy

    def set_strategy(self, strategy: PredictionStrategy):
        self._strategy = strategy

    @property
    def strategy_name(self):
        return self._strategy.name

    def predict(self, values: dict) -> dict:
        score = round(_clamp(self._strategy.predict(values)), 1)
        return {"strategy": self._strategy.name, "score": score,
                "grade": M.to_grade(score)["letter"], "risk": score < 50}
