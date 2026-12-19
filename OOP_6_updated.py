import time
import pickle
import csv
import json
import os
from enum import Enum
class MembershipType(Enum):
    BASIC = "Базовий"
    PREMIUM = "Преміум"
class MembershipStatus(Enum):
    ACTIVE = "Active"
    EXPIRED = "Expired"
class Membership:
    def __init__(self, price, days, timeout=1.0):
        self.price = price
        self.days = days
        if not isinstance(timeout, (int, float)) or isinstance(timeout, bool) or timeout <= 0:
            raise ValueError("Час використання має бути більшим за 0.")
        self._timeout = float(timeout)
        self._status = MembershipStatus.ACTIVE
        self._entered_at = None
    @property
    def price(self):
        return self._price
    @price.setter
    def price(self, value):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or value <= 0:
            raise ValueError("Ціна має бути більшою за 0.")
        self._price = float(value)
    @property
    def days(self):
        return self._days
    @days.setter
    def days(self, value):
        self._validate_duration(value)
        self._days = value
    @property
    def timeout(self):
        return self._timeout
    @property
    def status(self):
        return self._status
    def _validate_duration(self, value):
        if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= 365:
            raise ValueError("Тривалість має бути від 1 до 365 днів.")
    @property
    def membership_type(self):
        raise NotImplementedError
    def calculate_final_price(self):
        return self.price
    def get_info(self):
        return (
            f"{self.membership_type.value} абонемент | "
            f"{self.days} днів | "
            f"{self.calculate_final_price():.2f} грн"
        )
    def __str__(self):
        return self.get_info()
    def __repr__(self):
        return (
            f"{self.__class__.__name__}(price={self.price}, "
            f"days={self.days}, timeout={self.timeout})"
        )
    def __add__(self, other):
        if isinstance(other, Membership):
            return self.calculate_final_price() + other.calculate_final_price()
        if isinstance(other, (int, float)) and not isinstance(other, bool):
            if other < 0:
                raise ValueError("Сума не може бути від'ємною.")
            return self.__class__(
                self.price + other, self.days, self.timeout
            )
        return NotImplemented
    def __radd__(self, other):
        return self.__add__(other)
    def __lt__(self, other):
        if not isinstance(other, Membership):
            return NotImplemented
        return self.calculate_final_price() < other.calculate_final_price()
    def __eq__(self, other):
        if not isinstance(other, Membership):
            return NotImplemented
        return self.calculate_final_price() == other.calculate_final_price()
    def __enter__(self):
        self._entered_at = time.monotonic()
        self._status = MembershipStatus.ACTIVE
        print("[ENTER] Початок використання абонемента.")
        return self
    def __exit__(self, exc_type, exc_val, traceback):
        elapsed = time.monotonic() - self._entered_at
        if elapsed > self.timeout:
            self._status = MembershipStatus.EXPIRED
            print("[TIME-OUT] Час використання перевищено.")
        elif exc_type is not None:
            self._status = MembershipStatus.EXPIRED
            print(f"[EXIT] Виявлено помилку: {exc_val}")

        print("[EXIT] Контекст завершено, ресурси звільнено.")
        return False


class BasicMembership(Membership):
    @property
    def membership_type(self):
        return MembershipType.BASIC

    def calculate_final_price(self):
        return self.price

    def get_info(self):
        return f"[BASIC] {super().get_info()} | Послуги: тренажерна зала"


class PremiumMembership(Membership):
    def _validate_duration(self, value):
        super()._validate_duration(value)
        if value < 30:
            raise ValueError("Преміум-абонемент має тривати щонайменше 30 днів.")

    @property
    def membership_type(self):
        return MembershipType.PREMIUM

    def calculate_final_price(self):
        return self.price * 1.3

    def get_info(self):
        return (
            f"[PREMIUM] {super().get_info()} | "
            f"Послуги: тренажерна зала, басейн, сауна"
        )


class MembershipDiscount:
    def __init__(self, basic_discount=5, premium_discount=10):
        self.basic_discount = basic_discount
        self.premium_discount = premium_discount
        self.calls_count = 0
        self.history = []

    def __call__(self, membership):
        self.calls_count += 1

        if membership.membership_type == MembershipType.BASIC:
            discount = self.basic_discount
        else:
            discount = self.premium_discount

        final_price = membership.calculate_final_price() * (1 - discount / 100)

        self.history.append({
            "type": membership.membership_type.value,
            "original_price": membership.calculate_final_price(),
            "discount": discount,
            "final_price": final_price
        })

        return final_price


class ActiveMembershipIterator:
    def __init__(self, memberships):
        self.memberships = [
            item for item in memberships
            if item.status == MembershipStatus.ACTIVE
        ]
        self.index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.index >= len(self.memberships):
            raise StopIteration

        membership = self.memberships[self.index]
        self.index += 1
        return membership


class MembershipManager:
    def __init__(self, config=None):
        self._memberships = []
        self._config = dict(config or {})
        self._discount = MembershipDiscount(
            self._config.get("basic_discount", 5),
            self._config.get("premium_discount", 10)
        )

    def add_membership(self, membership):
        if not isinstance(membership, Membership):
            raise TypeError("Можна додавати лише об'єкти Membership.")

        self._memberships.append(membership)
        print(f"Додано: {membership.membership_type.value}")

    def show_all(self):
        print("\n--- СПИСОК АБОНЕМЕНТІВ ---")
        for membership in self:
            print(membership.get_info())

    def __iter__(self):
        return iter(sorted(
            self._memberships,
            key=lambda item: item.calculate_final_price()
        ))

    def __len__(self):
        return len(self._memberships)

    def calculate_discount(self, membership):
        return self._discount(membership)

    @property
    def discount(self):
        return self._discount

    def get_active_memberships(self):
        return ActiveMembershipIterator(self._memberships)

    def generate_memberships_by_pages(self, page_size):
        if not isinstance(page_size, int) or isinstance(page_size, bool) or page_size <= 0:
            raise ValueError("Розмір сторінки має бути додатним числом.")

        for start in range(0, len(self._memberships), page_size):
            yield self._memberships[start:start + page_size]

    # JSON: завантаження зовнішніх налаштувань
    @staticmethod
    def load_config(filename="config.json"):
        with open(filename, "r", encoding="utf-8") as file:
            config = json.load(file)

        print("[JSON] Налаштування успішно завантажено.")
        return config

    # PICKLE: збереження всієї системи
    def save_state(self, filename=None):
        filename = filename or self._config.get(
            "data_file", "memberships.pkl"
        )

        with open(filename, "wb") as file:
            pickle.dump(self, file)

        print(f"[PICKLE] Стан системи збережено у {filename}.")

    # PICKLE: відновлення всієї системи
    @classmethod
    def load_state(cls, filename="memberships.pkl", config=None):
        if not os.path.exists(filename):
            print("[PICKLE] Файл не знайдено. Створено нову систему.")
            return cls(config)

        with open(filename, "rb") as file:
            manager = pickle.load(file)

        if not isinstance(manager, cls):
            raise TypeError("Файл містить неправильний тип об'єкта.")

        # Застосовуємо актуальні налаштування навіть до завантаженого об'єкта.
        # Це важливо, якщо відсотки знижок змінилися у config.json.
        manager._config = dict(config or getattr(manager, "_config", {}))

        if not hasattr(manager, "_discount"):
            manager._discount = MembershipDiscount()

        manager._discount.basic_discount = manager._config.get(
            "basic_discount", 5
        )
        manager._discount.premium_discount = manager._config.get(
            "premium_discount", 10
        )

        print(
            f"[PICKLE] Відновлено абонементів: {len(manager)}"
        )
        return manager

    # CSV: експорт даних у таблицю
    def export_to_csv(self, filename=None):
        filename = filename or self._config.get(
            "csv_file", "memberships.csv"
        )

        with open(
            filename, "w", newline="", encoding="utf-8-sig"
        ) as file:
            writer = csv.writer(file, delimiter=";")

            writer.writerow([
                "Тип абонемента",
                "Ціна",
                "Тривалість (днів)",
                "Кінцева ціна",
                "Статус"
            ])

            for membership in self._memberships:
                writer.writerow([
                    membership.membership_type.value,
                    membership.price,
                    membership.days,
                    round(membership.calculate_final_price(), 2),
                    membership.status.value
                ])

        print(f"[CSV] Звіт успішно експортовано: {filename}")


def read_membership(membership_class, title):
    while True:
        try:
            print(f"\n--- Створення абонемента: {title} ---")
            price = float(input("Введіть ціну абонемента: "))
            days = int(input("Введіть термін дії (днів): "))
            return membership_class(
                price, days,
                float(CONFIG.get("timeout", 1.0))
            )
        except ValueError as error:
            print(f"Помилка введення: {error}. Спробуйте ще раз.")


def main():
    global CONFIG

    print("=== СИСТЕМА УПРАВЛІННЯ СПОРТИВНИМ КЛУБОМ ===")

    # Завантаження JSON
    try:
        CONFIG = MembershipManager.load_config()
    except FileNotFoundError:
        print("[JSON] Конфігурацію не знайдено. Використано налаштування за замовчуванням.")
        CONFIG = {
            "club_name": "Спортивний клуб",
            "page_size": 3,
            "basic_discount": 5,
            "premium_discount": 10,
            "timeout": 1,
            "data_file": "memberships.pkl",
            "csv_file": "memberships.csv"
        }

    # Додаємо значення за замовчуванням для відсутніх ключів JSON.
    defaults = {
        "club_name": "Спортивний клуб",
        "page_size": 3,
        "basic_discount": 5,
        "premium_discount": 10,
        "timeout": 1,
        "data_file": "memberships.pkl",
        "csv_file": "memberships.csv"
    }
    defaults.update(CONFIG)
    CONFIG = defaults

    print(f"Клуб: {CONFIG['club_name']}")
    print(f"Розмір сторінки: {CONFIG['page_size']}")

    # Відновлення системи або створення нової
    manager = MembershipManager.load_state(
        CONFIG.get("data_file", "memberships.pkl"),
        CONFIG
    )

    # Додавання даних, якщо система порожня
    if len(manager) == 0:
        basic = read_membership(BasicMembership, "Базовий")
        premium = read_membership(PremiumMembership, "Преміум")

        manager.add_membership(basic)
        manager.add_membership(premium)

    manager.show_all()

    # Розрахунок знижок
    print("\n--- ФУНКТОР: РОЗРАХУНОК ЗНИЖКИ ---")

    for membership in manager:
        final_price = manager.calculate_discount(membership)
        print(
            f"{membership.membership_type.value}: "
            f"{final_price:.2f} грн"
        )

    print(f"Кількість викликів: {manager.discount.calls_count}")

    # Власний ітератор
    print("\n--- ВЛАСНИЙ ІТЕРАТОР: АКТИВНІ АБОНЕМЕНТИ ---")

    for membership in manager.get_active_memberships():
        print(membership.get_info())

    # Генератор
    print("\n--- ГЕНЕРАТОР: ВИДАЧА АБОНЕМЕНТІВ СТОРІНКАМИ ---")

    page_size = CONFIG.get("page_size", 3)

    for number, page in enumerate(
        manager.generate_memberships_by_pages(page_size), start=1
    ):
        print(f"\nСторінка {number}:")
        for membership in page:
            print(membership.get_info())
    # Збереження через pickle
    print("\n--- ЗБЕРЕЖЕННЯ ДАНИХ (PICKLE) ---")
    manager.save_state()
    # Перевірка відновлення
    print("\n--- ПЕРЕВІРКА ВІДНОВЛЕННЯ ДАНИХ ---")
    restored_manager = MembershipManager.load_state(
        CONFIG.get("data_file", "memberships.pkl"),
        CONFIG
    )
    restored_manager.show_all()
    # Експорт CSV
    print("\n--- ЕКСПОРТ ДАНИХ (CSV) ---")
    restored_manager.export_to_csv()
    print("\n=== ПРОГРАМУ ЗАВЕРШЕНО ===")
if __name__ == "__main__":
    CONFIG = {}
    main()
