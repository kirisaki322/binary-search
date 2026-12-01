"""Build the search examples, timing data and comparison graph."""

import csv
from pathlib import Path
import random
from statistics import median
from timeit import Timer

from binary_search import binary_search
from linear_search import linear_search


ROOT = Path(__file__).resolve().parent
SIZES = (10, 100, 1_000, 10_000, 100_000)
REPEATS = 7


def demonstrate():
    items = sorted(random.Random(42).sample(range(-999, 1000), 100))
    targets = (items[0], items[37], items[73], items[-1], 1001)
    return items, [(target, binary_search(items, target)) for target in targets]


def benchmark():
    for size in SIZES:
        items = list(range(size))
        linear_calls = max(50, 500_000 // size)
        binary_calls = 20_000
        linear_timer = Timer(lambda: linear_search(items, -1))
        binary_timer = Timer(lambda: binary_search(items, -1))
        linear_samples = []
        binary_samples = []
        for _ in range(REPEATS):
            linear_samples.append(linear_timer.timeit(linear_calls) * 1_000_000 / linear_calls)
            binary_samples.append(binary_timer.timeit(binary_calls) * 1_000_000 / binary_calls)
        linear_us = median(linear_samples)
        binary_us = median(binary_samples)
        yield size, linear_calls, binary_calls, linear_us, binary_us, linear_us / binary_us


def draw_chart(rows):
    import matplotlib

    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FixedLocator, FuncFormatter

    sizes, _, _, linear, binary, _ = zip(*rows)
    figure, axis = plt.subplots(figsize=(8, 4.8), layout='constrained')
    figure.patch.set_facecolor('#f4f7fc')
    axis.plot(sizes, linear, color='#2458a6', marker='o', label='Линейный поиск', linewidth=2)
    axis.plot(sizes, binary, color='#a34b1b', marker='s', label='Бинарный поиск', linewidth=2)
    axis.set(xscale='log', yscale='log', title='Поиск отсутствующего числа',
             xlabel='Размер списка, элементов', ylabel='Медианное время одного поиска, мкс')
    axis.xaxis.set_major_locator(FixedLocator(sizes))
    axis.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f'{value:,.0f}'.replace(',', ' ')))
    axis.grid(alpha=0.25)
    axis.legend(loc='upper left', frameon=False)
    figure.savefig(ROOT / 'benchmark.png', dpi=180)
    plt.close(figure)


def write_report(items, matches, rows):
    lines = [
        '# Результаты эксперимента', '',
        '## Поиск в списке из 100 чисел', '',
        'Список создан выражением `sorted(random.Random(42).sample(range(-999, 1000), 100))`. Индексация начинается с нуля.', '',
        '| Искомое число | Полученный индекс |', '|---:|---:|',
        *(f'| {target} | {index} |' for target, index in matches), '', 'Полный список по порядку', '', '```text',
        *(', '.join(map(str, items[start:start + 10])) + (',' if start < 90 else '') for start in range(0, 100, 10)),
        '```', '', '## Время работы', '',
        'Оба алгоритма искали отсутствующее значение `-1` в одном и том же заранее созданном списке `list(range(n))` для каждого размера. Каждое число в таблице — медиана времени одного вызова по семи сериям `timeit`. Число вызовов в серии указано в `benchmark.csv` для каждого алгоритма.', '',
        '| Элементов | Линейный, мкс | Бинарный, мкс | Линейный / бинарный |', '|---:|---:|---:|---:|',
        *(f'| {size} | {linear:.3f} | {binary:.3f} | {ratio:.2f} |' for size, _, _, linear, binary, ratio in rows), '',
        '![График сравнения](benchmark.png)', '',
        'Обе оси логарифмические. С увеличением списка время линейного поиска растёт заметно быстрее. На коротких списках результат зависит от накладных расходов, а линейный поиск может оказаться быстрее. Замер относится к отсутствующему значению. Если значение находится в начале списка, линейный поиск может завершиться после одного сравнения.', '',
    ]
    (ROOT / 'results.md').write_text('\n'.join(lines), encoding='utf-8')
    with (ROOT / 'benchmark.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(('size', 'linear_calls', 'binary_calls', 'linear_us', 'binary_us', 'linear_to_binary_ratio'))
        writer.writerows(rows)


if __name__ == '__main__':
    items, matches = demonstrate()
    rows = list(benchmark())
    draw_chart(rows)
    write_report(items, matches, rows)
