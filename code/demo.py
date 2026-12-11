"""Strategy паттернінің демонстрациясы:  python code/demo.py"""
from strategy import (GradePredictor, LinearRegressionStrategy,
                      WeightedAverageStrategy, ConservativeStrategy)

student = {"attendance": 55, "study_hours": 2, "prev_score": 62, "homework": 58, "midterm": 50}
predictor = GradePredictor(LinearRegressionStrategy())

print("Студент:", student)
for strategy in (LinearRegressionStrategy(), WeightedAverageStrategy(), ConservativeStrategy()):
    predictor.set_strategy(strategy)          # алгоритмді жұмыс кезінде ауыстыру
    r = predictor.predict(student)
    print(f"  {r['strategy']:<18} -> {r['score']:>5}  {r['grade']:<3} қауіп: {r['risk']}")
