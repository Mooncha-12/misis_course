# === ВАРИАНТ ===
# ДЗ3 · вариант для: Mooncha-12
# Логи — в папке hw3/logs/ (их создал hw_variant.py). Файл <сервер>.log пишет сервер <сервер>.
# SERVER_TIMEZONES: сервер -> часовой пояс, где он стоит (имя для zoneinfo.ZoneInfo).
# Время в строке без пояса (без Z и без +03:00) — местное время сервера в этом поясе.
SERVER_TIMEZONES = {
    "mail": "Europe/Lisbon",
    "orders": "Europe/Rome",
    "queue": "Asia/Novosibirsk",
    "storage": "UTC",
}
# === КОНЕЦ ВАРИАНТА ===

import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


BASE_DIR = Path(__file__).resolve().parent
LOGS_DIR = BASE_DIR / "logs"
LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
MOSCOW = ZoneInfo("Europe/Moscow")


def read_log(filepath: Path) -> str:
    data = filepath.read_bytes()
    try:
        # utf-8-sig читает обычный UTF-8 и удаляет BOM, если он есть
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1251")


def parse_line(line: str) -> tuple[datetime, str, str]:
    # Внутри сообщения тоже может встретиться разделитель
    parts = line.strip().split(" | ", maxsplit=2)
    if len(parts) != 3:
        raise ValueError("Ожидались время, уровень и непустое сообщение")

    time_text, level, message = parts
    if level not in LEVELS:
        raise ValueError(f"Неизвестный уровень: {level!r}")

    timestamp = datetime.fromisoformat(time_text)
    return timestamp, level, message


def find_longest_gap(times: list[datetime]) -> dict | None:
    if len(times) < 2:
        return None

    times = sorted(times)
    start, end = times[0], times[1]
    for i in range(1, len(times)):
        # При равной длительности сохраняем самый ранний промежуток
        if times[i] - times[i - 1] > end - start:
            start, end = times[i - 1], times[i]

    return {
        "start": start.isoformat(),
        "end": end.isoformat(),
        "seconds": int((end - start).total_seconds()),
    }


parsed = []
bad_lines = []

for filepath in sorted(LOGS_DIR.glob("*.log")):
    if not filepath.is_file():
        continue

    text = read_log(filepath)
    server_zone = ZoneInfo(SERVER_TIMEZONES[filepath.stem])
    previous_time = None
    repeated_hour = None

    for line_no, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line:
            continue

        try:
            timestamp, level, message = parse_line(line)
        except ValueError as error:
            bad_lines.append({
                "file": filepath.name,
                "line_no": line_no,
                "reason": str(error),
            })
            print(f"{filepath.name}, строка {line_no}: {error}")
            continue

        # Если в записи уже есть Z или смещение, сохраняем этот пояс
        if timestamp.tzinfo is None:
            hour = (timestamp.date(), timestamp.hour)
            if previous_time is not None and timestamp < previous_time:
                # Часы перевели назад. Этот час идёт второй раз
                repeated_hour = hour
            previous_time = timestamp

            fold = 1 if hour == repeated_hour else 0
            timestamp = timestamp.replace(tzinfo=server_zone, fold=fold)

        moscow_time = timestamp.astimezone(MOSCOW)
        parsed.append((moscow_time, level, message))

levels = {level: 0 for level in LEVELS}
errors_by_hour_msk = {f"{hour:02d}": 0 for hour in range(24)}
error_counts = {}
times = []

for timestamp, level, message in parsed:
    levels[level] += 1
    times.append(timestamp)

    if level == "ERROR":
        hour = f"{timestamp.hour:02d}"
        errors_by_hour_msk[hour] += 1

        
        template = re.sub(r"\d+", "<N>", message)
        error_counts[template] = error_counts.get(template, 0) + 1

# Сначала по убыванию частоты, при равенстве - по алфавиту
sorted_errors = sorted(error_counts.items(), key=lambda item: (-item[1], item[0]))
top_errors = [[template, count] for template, count in sorted_errors[:5]]
longest_gap = find_longest_gap(times)

print(f"\nРазобрано строк: {len(parsed)}")
print(f"Повреждённых строк: {len(bad_lines)}")

print("\nУровни событий")
for level, count in levels.items():
    print(f"{level:<10} {count:>5}")

print("\nОшибки ERROR по часам (МСК)")
for hour, count in errors_by_hour_msk.items():
    print(f"{hour}:00  {count:>4}")

print("\nТоп-5 ошибок")
for template, count in top_errors:
    print(f"{count:>4}  {template}")

print("\nСамый длинный промежуток без событий (МСК)")
if longest_gap is None:
    print("Недостаточно событий для расчёта")
else:
    print(f"Начало: {longest_gap['start']}")
    print(f"Конец:  {longest_gap['end']}")
    print(f"Длительность: {longest_gap['seconds']} с")
