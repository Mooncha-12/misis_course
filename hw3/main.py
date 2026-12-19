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

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
LOGS_DIR = BASE_DIR / "logs"


def read_log(filepath: Path) -> str:
    data = filepath.read_bytes()
    try:
        # utf-8-sig читает обычный UTF-8 и удаляет BOM, если он есть.
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1251")


for filepath in sorted(LOGS_DIR.glob("*.log")):
    if not filepath.is_file():
        continue

    print(f"\nФайл: {filepath.name} | Сервер: {filepath.stem}")
    text = read_log(filepath)

    for line_no, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        print(f"{line_no:4} | {line}")
