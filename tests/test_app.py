"""Автотесттер (docs/tests.md-дегі тест-кейстер).  Іске қосу:  python tests/test_app.py"""
import json, os, sys, tempfile, threading, time, unittest, urllib.error, urllib.request
from http.server import ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
import db  # noqa: E402
db.PATH = os.path.join(tempfile.mkdtemp(), "test_history.db")   # нақты тарихты бұзбау үшін
import server  # noqa: E402
import model as M  # noqa: E402


def call(base, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(base + path, data=data, headers={"Content-Type": "application/json"} if data else {})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def vals(att=90, study=12, prev=78, hw=85, mid=80, **extra):
    d = dict(attendance=att, study_hours=study, prev_score=prev, homework=hw, midterm=mid); d.update(extra); return d


class AppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    # ---------- оң және шекаралық тесттер ----------
    def test_tc01_typical_student(self):
        code, r = call(self.base, "/api/predict", vals())
        self.assertEqual(code, 200); self.assertTrue(70 <= r["score"] < 80); self.assertEqual(r["grade"]["letter"][0], "B")

    def test_tc02_excellent_student(self):
        code, r = call(self.base, "/api/predict", vals(100, 25, 95, 100, 95))
        self.assertEqual(code, 200); self.assertGreaterEqual(r["score"], 90); self.assertEqual(r["grade"]["letter"][0], "A")

    def test_tc03_weak_student_risk(self):
        code, r = call(self.base, "/api/predict", vals(40, 2, 40, 35, 30))
        self.assertEqual(code, 200); self.assertLess(r["score"], 50); self.assertTrue(r["risk"]); self.assertEqual(r["grade"]["letter"], "F")

    def test_tc04_lower_boundary(self):
        code, r = call(self.base, "/api/predict", vals(0, 0, 0, 0, 0))
        self.assertEqual(code, 200); self.assertGreaterEqual(r["score"], 0)

    def test_tc05_upper_boundary_clamped(self):
        code, r = call(self.base, "/api/predict", vals(100, 40, 100, 100, 100))
        self.assertEqual(code, 200); self.assertLessEqual(r["score"], 100)

    def test_tc06_grade_scale_boundaries(self):
        self.assertEqual(M.to_grade(95)["letter"], "A"); self.assertEqual(M.to_grade(94.9)["letter"], "A-")
        self.assertEqual(M.to_grade(50)["letter"], "D"); self.assertEqual(M.to_grade(49.9)["letter"], "F")

    def test_tc07_tips_for_weak_midterm(self):
        code, r = call(self.base, "/api/predict", vals(95, 20, 90, 95, 15))
        self.assertEqual(code, 200); self.assertTrue(any("Аралық бақылау" in t for t in r["tips"]))

    def test_tc08_batch_csv(self):
        csv = ("student,attendance,study_hours,prev_score,homework,midterm\n"
               "Айдос,95,14,82,95,88\nМадина,70,6,65,60,55\nЕржан,50,2,48,40,35\n")
        code, r = call(self.base, "/api/batch", {"csv": csv})
        self.assertEqual(code, 200); self.assertEqual(len(r), 3); self.assertTrue(r[2]["risk"]); self.assertFalse(r[0]["risk"])

    def test_tc09_history_saved(self):
        call(self.base, "/api/predict", vals(student="Тест Студент"))
        code, h = call(self.base, "/api/history")
        self.assertEqual(code, 200); self.assertEqual(h[0]["student"], "Тест Студент")

    def test_tc10_model_accuracy(self):
        code, info = call(self.base, "/api/info")
        self.assertEqual(code, 200); self.assertGreaterEqual(info["metrics"]["r2"], 0.8)

    # ---------- негатив тесттер ----------
    def test_tc11_negative_out_of_range(self):
        code, r = call(self.base, "/api/predict", vals(att=150))
        self.assertEqual(code, 400); self.assertIn("қатысу", r["error"].lower())

    def test_tc12_negative_not_a_number(self):
        code, r = call(self.base, "/api/predict", vals(mid="abc"))
        self.assertEqual(code, 400); self.assertIn("error", r)

    def test_tc13_negative_missing_field(self):
        body = vals(); del body["study_hours"]
        code, r = call(self.base, "/api/predict", body)
        self.assertEqual(code, 400)

    def test_tc14_negative_bad_csv_row(self):
        csv = "student,attendance,study_hours,prev_score,homework,midterm\nАйдос,95,14,82,95,188\n"
        code, r = call(self.base, "/api/batch", {"csv": csv})
        self.assertEqual(code, 400)


class PerformanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def test_np1_single_prediction_latency(self):      # НФТ-П1: орташа жауап уақыты <= 200 мс
        t = time.perf_counter()
        for _ in range(50):
            call(self.base, "/api/predict", vals())
        avg_ms = (time.perf_counter() - t) / 50 * 1000
        print(f"\n  [НФТ-П1] орташа жауап уақыты: {avg_ms:.1f} мс (талап: <= 200 мс)")
        self.assertLessEqual(avg_ms, 200)

    def test_np2_batch_500_rows(self):                   # НФТ-П2: 500 жол <= 5 с
        rows = "\n".join(f"S{i},{60+i%40},{5+i%15},{50+i%50},{50+i%50},{40+i%60}" for i in range(500))
        csv = "student,attendance,study_hours,prev_score,homework,midterm\n" + rows
        t = time.perf_counter(); code, r = call(self.base, "/api/batch", {"csv": csv}); sec = time.perf_counter() - t
        print(f"\n  [НФТ-П2] 500 жол: {sec:.2f} с (талап: <= 5 с)")
        self.assertEqual(code, 200); self.assertEqual(len(r), 500); self.assertLessEqual(sec, 5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
