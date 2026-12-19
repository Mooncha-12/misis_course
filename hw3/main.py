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

import json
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
        parsed.append((moscow_time, level, message, filepath.stem))

levels = {level: 0 for level in LEVELS}
errors_by_hour_msk = {f"{hour:02d}": 0 for hour in range(24)}
error_counts = {}
times = []

for timestamp, level, message, server in parsed:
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

report = {
    "levels": levels,
    "errors_by_hour_msk": errors_by_hour_msk,
    "top_errors": top_errors,
    "longest_gap": longest_gap,
    "bad_lines": bad_lines,
}
with open(BASE_DIR / "report.json", "w", encoding="utf-8") as file:
    json.dump(report, file, ensure_ascii=False, indent=2)

lines = [
    "ОТЧЁТ ПО ЛОГАМ | Время московское",
    f"Разобрано строк: {len(parsed)}. Повреждено: {len(bad_lines)}.",
]
if levels["ERROR"]:
    peak = max(errors_by_hour_msk.values())
    peak_hours = [hour + ":00" for hour, count in errors_by_hour_msk.items() if count == peak]
    lines.append(f"Всего ERROR: {levels['ERROR']}. Максимум за час: {peak} ({', '.join(peak_hours)} МСК, по всем дням).")

lines.append("\nСамый длинный перерыв в записях всех серверов")
if longest_gap is None:
    lines.append("Недостаточно событий для расчёта")
else:
    minutes = longest_gap["seconds"] // 60
    seconds = longest_gap["seconds"] % 60
    lines.append(f"Длительность: {minutes} мин {seconds} с")
    for key, label in [("start", "Начало"), ("end", "Конец")]:
        moment = datetime.fromisoformat(longest_gap[key])
        lines.append(f"{label}: {moment:%d.%m.%Y %H:%M:%S}")
        for timestamp, level, message, server in parsed:
            if timestamp == moment:
                lines.append(f"  {server} | {level} | {message}")

lines.append("\nУровни событий")
for level, count in levels.items():
    lines.append(f"{level:<10} {count:>5}")

lines.append("\nТоп-5 ошибок ERROR")
for template, count in top_errors:
    lines.append(f"{count:>4}  {template}")

lines.append("\nОшибки ERROR по часам (МСК)")
for hour, count in errors_by_hour_msk.items():
    lines.append(f"{hour}:00  {count:>4}")

lines.append(f"\nНераспознанные строки: {len(bad_lines)}")
for entry in bad_lines:
    lines.append(f"{entry['file']}, строка {entry['line_no']}: {entry['reason']}")

summary = "\n".join(lines)
(BASE_DIR / "report.txt").write_text(summary + "\n", encoding="utf-8")
print(summary)
