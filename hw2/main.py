LOG = """
Мария заплатила 1 600₽ за ужин, на всех
Маша: продукты 4 133.43, на Наташу, Сережу
masha — 3 183.50 р, лимонад, все кроме Тани, Натальи, марии и Александра
Вася заплатил 8 880.50 р за аренду машины, на всех
василий — 3210, музей, все кроме Александра, маши и Васи
Таня: продукты на рынке 2 914.99₽, на Александра, Таню, Сергея и Василия
tanya заплатила 14450 руб за трансфер, на всех
маша — 3 718.77 р, квест, все кроме Наташи и Василия
Татьяна: фрукты 3847 ₽, на Наташу, сергея, Васю, Александра
Вася — 3210 р, музей, все кроме Маши, василия, Александра
"""


ALIASES = {
    "александр": "Александр", "саша": "Александр", "александра": "Александр",
    "сашу": "Александр", "саши": "Александр", "sasha": "Александр",
    "василий": "Василий", "вася": "Василий", "василия": "Василий",
    "васю": "Василий", "васи": "Василий", "vasya": "Василий",
    "мария": "Мария", "маша": "Мария", "марию": "Мария", "машу": "Мария",
    "марии": "Мария", "маши": "Мария", "masha": "Мария",
    "наталья": "Наталья", "наташа": "Наталья", "наталью": "Наталья",
    "наташу": "Наталья", "натальи": "Наталья", "наташи": "Наталья",
    "natasha": "Наталья",
    "сергей": "Сергей", "серёжа": "Сергей", "сережа": "Сергей",
    "сергея": "Сергей", "серёжу": "Сергей", "сережу": "Сергей",
    "серёжи": "Сергей", "сережи": "Сергей", "seryozha": "Сергей",
    "татьяна": "Татьяна", "таня": "Татьяна", "татьяну": "Татьяна",
    "таню": "Татьяна", "татьяны": "Татьяна", "тани": "Татьяна",
    "tanya": "Татьяна",
}


sort_ALIASES = sorted(set(ALIASES.values()))

balance = {}
for i in sort_ALIASES:
    balance[i] = 0

structured_LOG = LOG.split("\n")[1:-1]


seen = set()
payers = set()

all_participants = set(sort_ALIASES)

for i in structured_LOG:
    # Извлечение из текста плательщиков
    strr = i.split(" ")
    correct_payer = ALIASES[strr[0].lower().strip(":;,!")]


    # Извлечение из текста суммы
    summ = ""
    count_dot = False
    
    for char in i:
        if char.isdigit():
            summ += char
        
        if char == ".":
            count_dot = True

    if not count_dot:
        summ += "00"

    # Извлечение из текста участников траты
    participants = set()

    for j in range(1, len(strr)):
        name = strr[j].lower().strip(":;,!")

        if name in ALIASES:
            participants.add(ALIASES[name])

    if "на всех" in i.lower():
        participants = set(sort_ALIASES)
    elif "все кроме" in i.lower():
        participants = set(sort_ALIASES) - participants

    expense = (correct_payer, int(summ), tuple(sorted(participants)))

    if expense in seen:
        continue
    seen.add(expense)

    payers.add(correct_payer)

    all_participants &= participants


    balance[correct_payer] += int(summ)
    for_each = int(summ) // len(participants)
    remains = int(summ) % len(participants)

    for index, person in enumerate(sorted(participants)):
        if index < remains:
            balance[person] -= 1
        balance[person] -= for_each


person_not_payer = set(sort_ALIASES) - payers

debtors = []
creditors = []
transfers = []

for person, amount in balance.items():
    if amount < 0:
        debtors.append(person)
    elif amount > 0:
        creditors.append(person)

i = 0
j = 0

print("БАЛАНС ДО ПЕРЕВОДОВ")
print("-" * 46)
for person, amount in sorted(balance.items()):
    money = f"{amount / 100:+,.2f}".replace(",", " ")
    print(f"{person:<30}{money:>14} ₽")

print("\nСТАТИСТИКА")
print("-" * 46)
print(f"Уникальных трат: {len(seen)}")
print("Ни разу не платили:", ", ".join(sorted(person_not_payer)) or "никто")
print("Участвовали во всех тратах:", ", ".join(sorted(all_participants)) or "никто")

while i < len(debtors) and j < len(creditors):
    amount = min(abs(balance[debtors[i]]), balance[creditors[j]])

    balance[debtors[i]] += amount
    balance[creditors[j]] -= amount

    transfers.append((debtors[i], creditors[j], amount))
    if balance[debtors[i]] == 0:
        i += 1
    if balance[creditors[j]] == 0:
        j += 1

print("\nПЕРЕВОДЫ")
print(f"{'От кого':<15}{'Кому':<15}{'Сумма':>16}")
print("-" * 46)
for debtor, creditor, amount in sorted(transfers):
    money = f"{amount / 100:,.2f}".replace(",", " ")
    print(f"{debtor:<15}{creditor:<15}{money:>14} ₽")

print("-" * 46)
print(f"Всего переводов: {len(transfers)}")
if all(amount == 0 for amount in balance.values()):
    print("После переводов долгов не останется.")
else:
    print("Остались непогашенные долги.")
