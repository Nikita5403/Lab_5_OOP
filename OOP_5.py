import time
from enum import Enum
class MembershipType(Enum):
    BASIC = "Базовий"
    PREMIUM = "Преміум"
class MembershipStatus(Enum):
    ACTIVE = "Active"
    EXPIRED = "Expired"
class Membership:
    def __init__(self, price: float, days: int, timeout: float = 1.0):
        self.price = price
        self.days = days

        if not isinstance(timeout, (int, float)) or isinstance(timeout, bool) or timeout <= 0:
            raise ValueError("Час використання має бути більшим за 0 секунд.")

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
            f"{self.membership_type.value} абонемент | {self.days} днів | "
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
            return self.__class__(self.price + other, self.days, self.timeout)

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
            raise ValueError(
                "Преміум-абонемент має тривати щонайменше 30 днів."
            )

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


# ФУНКТОР
class MembershipDiscount:
    def __init__(self):
        self.calls_count = 0
        self.history = []

    def __call__(self, membership):
        if not isinstance(membership, Membership):
            raise TypeError("Потрібно передати об'єкт Membership.")

        self.calls_count += 1

        original_price = membership.calculate_final_price()

        if membership.membership_type == MembershipType.PREMIUM:
            discount = 0.10
        else:
            discount = 0.05

        final_price = original_price * (1 - discount)

        self.history.append({
            "type": membership.membership_type.value,
            "original_price": original_price,
            "discount": discount * 100,
            "final_price": final_price
        })

        return final_price


# ВЛАСНИЙ ІТЕРАТОР
class ActiveMembershipIterator:
    def __init__(self, memberships):
        self.memberships = memberships
        self.index = 0

    def __iter__(self):
        return self

    def __next__(self):
        while self.index < len(self.memberships):
            membership = self.memberships[self.index]
            self.index += 1

            if membership.status == MembershipStatus.ACTIVE:
                return membership

        raise StopIteration


# МЕНЕДЖЕР
class MembershipManager:
    def __init__(self):
        self._memberships = []
        self._discount = MembershipDiscount()

    def add_membership(self, membership: Membership):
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

    # Використання функтора
    def calculate_discount(self, membership):
        return self._discount(membership)

    @property
    def discount(self):
        return self._discount

    # Використання власного ітератора
    def get_active_memberships(self):
        return ActiveMembershipIterator(self._memberships)

    # Генератор з пагінацією
    def generate_memberships_by_pages(self, page_size=3):
        if not isinstance(page_size, int) or isinstance(page_size, bool) or page_size <= 0:
            raise ValueError("Розмір сторінки має бути більшим за 0.")

        for start in range(0, len(self._memberships), page_size):
            yield self._memberships[start:start + page_size]


def read_value(prompt, converter):
    while True:
        try:
            return converter(input(prompt))
        except ValueError:
            print("Помилка введення. Спробуйте ще раз.")


def read_membership(membership_class, title):
    while True:
        print(f"\n--- Створення абонемента: {title} ---")

        price = read_value("Введіть ціну абонемента: ", float)
        days = read_value("Введіть термін дії (днів): ", int)

        try:
            return membership_class(price, days)
        except ValueError as error:
            print(f"Помилка: {error}")


def main():
    print("=== СИСТЕМА УПРАВЛІННЯ СПОРТИВНИМ КЛУБОМ ===")

    manager = MembershipManager()

    # Створення двох абонементів користувачем
    basic = read_membership(BasicMembership, "Базовий")
    premium = read_membership(PremiumMembership, "Преміум")

    manager.add_membership(basic)
    manager.add_membership(premium)

    # Додаткові тестові об'єкти для демонстрації пагінації
    manager.add_membership(BasicMembership(900, 15))
    manager.add_membership(PremiumMembership(3000, 30))

    manager.show_all()

    # Демонстрація функтора
    print("\n--- ФУНКТОР: РОЗРАХУНОК ЗНИЖКИ ---")
    print(
        f"Базовий абонемент після знижки: "
        f"{manager.calculate_discount(basic):.2f} грн"
    )
    print(
        f"Преміум-абонемент після знижки: "
        f"{manager.calculate_discount(premium):.2f} грн"
    )
    print(
        f"Кількість викликів функтора: "
        f"{manager.discount.calls_count}"
    )
    print("Історія розрахунків:")
    for item in manager.discount.history:
        print(item)

    # Демонстрація власного ітератора
    print("\n--- ВЛАСНИЙ ІТЕРАТОР: АКТИВНІ АБОНЕМЕНТИ ---")
    for membership in manager.get_active_memberships():
        print(membership.get_info())
    # Демонстрація генератора
    print("\n--- ГЕНЕРАТОР: ВИДАЧА АБОНЕМЕНТІВ СТОРІНКАМИ ---")
    for page_number, page in enumerate(
        manager.generate_memberships_by_pages(3), start=1
    ):
        print(f"\nСторінка {page_number}:")
        for membership in page:
            print(membership.get_info())
    # Перевірка роботи контекстного менеджера
    print("\n--- ПЕРЕВІРКА TIME-OUT ---")

    with premium as active_membership:
        print(f"Використовується: {active_membership.get_info()}")
        time.sleep(premium.timeout + 0.2)

    print(f"Статус: {premium.status.value}")

    # Перевірка автоматичного завершення при помилці
    print("\n--- ПЕРЕВІРКА ОБРОБКИ ПОМИЛКИ ---")
    try:
        with basic as active_membership:
            print(f"Використовується: {active_membership.get_info()}")
            raise ValueError("Штучна помилка під час використання.")
    except ValueError as error:
        print(f"Обробка помилки: {error}")
    print(f"Статус: {basic.status.value}")
    print("\n=== ПРОГРАМУ ЗАВЕРШЕНО ===")
if __name__ == "__main__":
    main()
