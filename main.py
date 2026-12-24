"""Воспроизводимый анализ целых чисел. Запуск: python main.py"""
from pathlib import Path
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

SEED = 42
SIZE = 1000
LOW, HIGH = -10000, 10000


def generate():
    return pd.Series(np.random.default_rng(SEED).integers(LOW, HIGH + 1, SIZE),
                     name="Исходные данные")


def clean(raw):
    values = pd.to_numeric(pd.Series(raw), errors="coerce")
    valid = values.between(LOW, HIGH) & (values % 1 == 0)
    return values[valid].astype("int64").reset_index(drop=True)


def statistics(data):
    if len(data) < 2:
        raise ValueError("Для выборочного отклонения нужны два наблюдения")
    counts = data.value_counts()
    return {
        "Минимум": int(data.min()),
        "Максимум": int(data.max()),
        "Сумма": int(data.sum()),
        "Среднее": float(data.mean()),
        "Различных значений с частотой от двух": int((counts > 1).sum()),
        "Повторов сверх первого": int(data.duplicated().sum()),
        "Выборочное стандартное отклонение": float(data.std(ddof=1)),
        "Стандартное отклонение совокупности": float(data.std(ddof=0))
    }


def hundreds(x):
    return int(math.copysign(((abs(int(x)) + 50) // 100) * 100, x))


def make_table(data):
    return pd.DataFrame({
        "Исходные данные": data.to_numpy(),
        "По возрастанию": np.sort(data.to_numpy()),
        "По убыванию": np.sort(data.to_numpy())[::-1]
    })


def plots(frame, folder):
    def axes(title, xlabel, ylabel):
        fig, ax = plt.subplots(figsize=(9, 4.4), layout="constrained")
        ax.set_title(title, loc="left", fontsize=16, pad=12)
        ax.set(xlabel=xlabel, ylabel=ylabel)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#dce4ec")
        ax.set_axisbelow(True)
        return fig, ax

    def save(fig, name):
        fig.savefig(folder / name, dpi=200)
        plt.close(fig)

    raw = frame.iloc[:, 0]
    fig, ax = axes("Исходный ряд", "Индекс наблюдения", "Значение")
    ax.plot(raw.to_numpy(), color="#174e83", linewidth=.65)
    ax.set_xlim(0, len(raw)-1)
    save(fig, "series.png")
    freq = raw.map(hundreds).value_counts().sort_index()
    fig, ax = axes("Частоты после округления до сотен", "Округлённое значение", "Число наблюдений")
    ax.bar(freq.index, freq.values, width=98, color="#096d71")
    save(fig, "hist.png")
    fig, ax = axes("Два порядка одной выборки", "Позиция после сортировки", "Значение")
    for col, color in zip(frame.columns[1:], ["#124b83", "#b7471e"]):
        ax.plot(frame[col].to_numpy(), label=col, color=color, linewidth=2)
    ax.legend(loc="upper center", frameon=False)
    save(fig, "sorted.png")
    return freq


def main(folder):
    folder.mkdir(exist_ok=True, parents=True)
    data = clean(generate())
    if len(data) != SIZE:
        raise ValueError("После проверки осталось менее 1000 чисел")
    frame = make_table(data)
    freq = plots(frame, folder)
    frame.to_csv(folder / "data.csv", index=False, encoding="utf-8-sig")
    freq.to_csv(folder / "frequency.csv", header=["Частота"], encoding="utf-8-sig")
    lines = [f"Размер выборки: {len(data)}"]
    for key, value in statistics(data).items():
        lines.append(f"{key}: {value:.6f}" if isinstance(value, float) else f"{key}: {value}")
    lines.append(f"Сумма частот: {freq.sum()}")
    for label, part in [("Отрицательные", data[data < 0]), ("Нули", data[data == 0]),
                        ("Положительные", data[data > 0])]:
        lines.append(f"{label}: {len(part)} шт., сумма {part.sum()}")
    report = "\n".join(lines)
    print(report)
    (folder / "results.txt").write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main(Path(__file__).parent / "results")
