LEAP_A = 6
LEAP_B = 102
LEAP_C = 306

MONTHS = [
    ("лашовунь", 29, 29),
    ("Рубура", 36, 36),
    ("Среднемагеротень", 37, 37),
    ("Виденель", 21, 22),
    ("ДИЛАЗАТЕНЬ", 36, 36),
    ("Жутора", 32, 34),
    ("Павударь", 30, 30),
    ("Жовумуна", 26, 26),
    ("Будулин", 20, 22),
    ("Бамой", 27, 27),
    (" Липир", 22, 22),
]

WEEKDAYS = [
    "Падник", "Носорник", "Нодадник", "Зунка", "Налатень", "Винка",
    "Пунарник", "Гатуца", "Тинка",
]

FIRST_WEEKDAY = 5

year = int(input("Введите год: "))
month = int(input("Введите номер месяца: "))

#Проверка года:
while year < 1:
    print("Повторите ввод года")
    year = int(input())
    
#Проверка номера месяца:
while month < 1 or month > len(MONTHS):
    print("Повторите номер месяца: ")
    month = int(input())



sum_default_months = 0
sum_leap_months = 0
for i in MONTHS:
    sum_default_months += i[1]
    sum_leap_months += i[2]

### 1-ый и 2-ой пункт
if (year % LEAP_A == 0 and year % LEAP_C == 0) or (year % LEAP_A == 0 and year % LEAP_B != 0):
    print("Год високосный")
    print(f"{sum_leap_months} дней")
    is_leap = True
else:
    print("год не високосный")
    print(f"{sum_default_months} дней")
    is_leap = False


### 3-ий пункт
total_days = 0
for i in range(year):
    if i % LEAP_C == 0:
        total_days += sum_leap_months
    elif i % LEAP_B == 0:
        total_days += sum_default_months
    elif i % LEAP_A == 0:
        total_days += sum_leap_months
    else:
        total_days += sum_default_months


if is_leap:
    for i in range(month - 1):
        total_days += MONTHS[i][2]
else:
    for i in range(month - 1):
        total_days += MONTHS[i][1]


first_day = (FIRST_WEEKDAY + total_days) % len(WEEKDAYS)
print("Первый день недели года:", WEEKDAYS[first_day])

print(f"    {MONTHS[month - 1][0]} {year}   ")
print("ПД НС НД ЗН НЛ ВН ПН ГТ ТН")

for _ in range(first_day):
    print("   ", end="")


res_month = MONTHS[month - 1][2]
if not is_leap:
    res_month = MONTHS[month - 1][1]

current_weekday = first_day
for i in range(1, res_month + 1):
        
        print(f"{i:2d} ", end="")
        current_weekday += 1
    
        if current_weekday == len(WEEKDAYS):
            print()
            current_weekday = 0

