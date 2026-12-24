import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import contextlib
import io
import statistics
import pandas as pd
import main as m


class TestAnalysis(unittest.TestCase):
    def test_bounds(self):
        x = m.generate()
        self.assertEqual(len(x), 1000)
        self.assertTrue(x.between(-10000, 10000).all())
        self.assertTrue(x.equals(m.generate()))

    def test_clean(self):
        self.assertEqual(m.clean([-10000, None, "abc", 10001, 1.5, "3", 3, 10000]).tolist(),
                         [-10000, 3, 3, 10000])

    def test_stats(self):
        a = m.statistics(pd.Series([1, 1, 1, 5]))
        self.assertEqual(list(a.values())[:6], [1, 5, 8, 2, 1, 2])
        self.assertEqual(a["Выборочное стандартное отклонение"], 2)

    def test_small(self):
        with self.assertRaises(ValueError):
            m.statistics(pd.Series([1]))

    def test_rounding(self):
        self.assertEqual(list(map(m.hundreds, [-150, -50, -49, 49, 50, 150])),
                         [-200, -100, 0, 0, 100, 200])

    def test_order(self):
        a = m.make_table(pd.Series([4, -2, 4, 0]))
        self.assertEqual(a.iloc[:, 1].tolist(), [-2, 0, 4, 4])
        self.assertEqual(a.iloc[:, 2].tolist(), [4, 4, 0, -2])

    def test_project(self):
        with TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()) as log:
            folder = Path(tmp)
            m.main(folder)
            a = pd.read_csv(folder / "data.csv")
            self.assertEqual(a.shape, (1000, 3))
            self.assertEqual(a.iloc[:, 0].tolist(), m.generate().tolist())
            self.assertEqual(sorted(a.iloc[:, 0]), a.iloc[:, 1].tolist())
            self.assertEqual(sorted(a.iloc[:, 0], reverse=True), a.iloc[:, 2].tolist())
            self.assertAlmostEqual(statistics.stdev(a.iloc[:, 0].tolist()), a.iloc[:, 0].std())
            self.assertEqual(pd.read_csv(folder / "frequency.csv")["Частота"].sum(), 1000)
            self.assertEqual(log.getvalue().strip(), (folder / "results.txt").read_text(encoding="utf8"))
            for name in ["hist.png", "series.png", "sorted.png"]:
                self.assertEqual((folder / name).read_bytes()[:8], b"\x89PNG\r\n\x1a\n")


if __name__ == "__main__":
    unittest.main()
