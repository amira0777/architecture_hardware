"""Журнал Arduino Uno. Флаг --run пересобирает и проверяет программный стенд."""
import argparse
import csv
import io
import math
import os
from pathlib import Path
import random
import statistics as stats
import subprocess
import tempfile

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
SCREENS = HERE / 'screens'
CSV = HERE / 'telemetry.csv'
COLUMNS = 'time_ms,raw,voltage,sensor_ok,alarm'
INK, BLUE, ORANGE, TEAL = '#112942', '#3154ac', '#ce4d14', '#087464'


def stimulus():
    """Плато, подъём, две проверки границ шкалы и короткий импульс."""
    rng = random.Random(37)
    blocks = [[480 + rng.randint(-12, 12) for _ in range(8)] for _ in range(10)]
    for level in [510, 540, 570, 600, 613, 614, 630, 680, 730, 780, 830, 900,
                  980, 1017, 1018, 1023, 1023, 850, 790, 710, 650, 614, 613,
                  550, 420, 290, 160, 6, 5, 0, 0, 300, 450, 480]:
        blocks.append([level] * 8)
    for count in (1, 2, 3, 4, 5, 0):
        blocks.append([900] * count + [480] * (8-count))
    return blocks


def run_test():
    windows = stimulus()
    stream = ' '.join(str(v) for group in windows for v in group)
    with tempfile.TemporaryDirectory() as work:
        exe = Path(work) / ('bench.exe' if os.name == 'nt' else 'bench')
        subprocess.run([os.environ.get('CXX', 'g++'), '-std=c++17', '-Wall', '-Wextra',
                        str(HERE / 'bench.cpp'), '-o', str(exe)], check=True)
        for offset in (0, 2**32-300):
            command = [str(exe)] + (['rollover'] if offset else [])
            proc = subprocess.run(command, input=stream, text=True, capture_output=True)
            if proc.returncode:
                raise RuntimeError(proc.stderr[-500:])
            lines = proc.stdout.splitlines()
            feedback = proc.stderr.splitlines()
            if lines[0] != COLUMNS or len(lines) != 51 or len(feedback) != 400:
                raise ValueError('Неверное количество отсчётов или заголовок')
            prev = '0 0'
            for i, group in enumerate(windows):
                raw = math.floor(stats.mean(group) + .5)
                good = int(6 <= raw <= 1017)
                loud = int(good and raw >= 614)
                t = (offset + 200*(i+1)) % 2**32
                expected = f'{t},{raw},{5*raw/1023:.3f},{good},{loud}'
                state = f'{loud} {1000*loud}'
                if lines[i+1] != expected or feedback[8*i:8*i+8] != [prev]*7 + [state]:
                    raise ValueError(f'Ошибка в окне {i+1}')
                prev = state
            if offset == 0:
                journal = proc.stdout
    print('Проверено 2 прохода по 400 чтений, включая переполнение таймера.')
    plateau = windows[:10]
    print('СКО кодов на плато до и после усреднения',
          round(stats.stdev(sum(plateau, [])), 3),
          round(stats.stdev(math.floor(stats.mean(w)+.5) for w in plateau), 3))
    return journal


def load_data(text):
    reader = csv.reader(io.StringIO(text))
    if next(reader, []) != COLUMNS.split(','):
        raise ValueError('Ошибка в заголовке CSV')
    rows = []
    for line, (ms, raw, voltage, ok, alarm) in enumerate(reader, 2):
        t, r, v, good, active = int(ms), int(raw), float(voltage), int(ok), int(alarm)
        if not (0 <= t < 2**32 and 0 <= r <= 1023 and abs(v-r*5/1023) < .00051
                and good == int(5 < r < 1018) and active == int(good and r >= 614)):
            raise ValueError(f'Ошибочные поля в строке {line}')
        if rows and t/1000 <= rows[-1][0]:
            raise ValueError('В журнале время должно возрастать')
        rows.append((t/1000, r, v, good, active))
    if not rows:
        raise ValueError('Пустой журнал')
    return rows


def analyze(rows, destination):
    valid = [item for item in rows if item[3]]
    print(f'Всего {len(rows)}, принято {len(valid)}, исключено {len(rows)-len(valid)}')
    print('Записей с тревогой', sum(row[4] for row in rows))
    for label, k in [('Код АЦП', 1), ('Напряжение, В', 2)]:
        values = [item[k] for item in valid]
        if values:
            s = stats.stdev(values) if len(values) > 1 else float('nan')
            print(f'{label}   min {min(values)}   max {max(values)}   '
                  f'среднее {stats.mean(values):.5f}   медиана {stats.median(values)}   s {s:.5f}')

    fig, (a, b) = plt.subplots(2, 1, figsize=(10, 4.8), sharex=True,
                              height_ratios=(3.6, 1), layout='constrained')
    t, _, volt, ok, alarm = zip(*rows)
    a.set_title('A0   |   Напряжение и срабатывание сигнализации', loc='left',
                color=INK, fontsize=14, fontweight='bold', pad=12)
    a.plot(t, [v if g else math.nan for v, g in zip(volt, ok)], 'o-', color=BLUE,
           ms=4, lw=1.6, label='Принято')
    a.scatter([x for x,g in zip(t, ok) if not g], [v for v,g in zip(volt, ok) if not g],
              marker='x', color=ORANGE, s=50, label='Вне диапазона')
    a.axhline(3, color=ORANGE, ls='--', lw=1.25, label='Порог 3 В')
    a.set(ylim=(-.25, 5.3), ylabel='Напряжение, В')
    a.legend(frameon=False, loc='upper left', fontsize=9)
    b.fill_between(t, alarm, step='post', color=TEAL, alpha=.25)
    b.step(t, alarm, where='post', color=TEAL, lw=2)
    b.set(ylim=(-.1, 1.12), yticks=[0, 1], ylabel='alarm', xlabel='Время, с')
    for axis in (a, b):
        axis.spines[['top', 'right']].set_visible(False)
        axis.grid(alpha=.22)
    fig.savefig(destination, dpi=160)
    plt.close(fig)


def render_log(text):
    lines = text.splitlines()
    fig = plt.figure(figsize=(9.2, 5), facecolor=INK)
    fig.text(.04, .91, 'Журнал программы  /  стенд C++', color='white', size=16, weight='bold')
    fig.text(.04, .835, lines[0], family='monospace', size=12, color='#8ce4d8')
    for col, (start, end) in enumerate([(12, 27), (36, 51)]):
        for i, line in enumerate(lines[start:end]):
            fig.text(.04+.46*col, .76-.049*i, line, color='white', family='monospace', size=11)
    fig.savefig(SCREENS / 'serial_monitor.png', dpi=150, bbox_inches='tight', pad_inches=.18)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', action='store_true', help='Собрать и запустить скетч на ПК')
    parser.add_argument('file', type=Path, nargs='?')
    args = parser.parse_args()
    if args.run and args.file:
        parser.error('Выберите один режим')
    data = run_test() if args.run else (args.file or CSV).read_text(encoding='utf-8-sig')
    rows = load_data(data)
    SCREENS.mkdir(exist_ok=True)
    if args.run:
        CSV.write_bytes(data.encode('ascii'))
        render_log(data)
    analyze(rows, args.file.with_suffix('.png') if args.file else SCREENS / 'plot.png')


if __name__ == '__main__':
    main()
