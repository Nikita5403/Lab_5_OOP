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
        if (not isinstance(timeout, (int, float))
                or isinstance(timeout, bool) or timeout <= 0):
            raise ValueError("Час використання має бути більшим за 0 секунд.")
        self._timeout = float(timeout)
        self._status = MembershipStatus.ACTIVE
        self._entered_at = None
    @property
    def price(self):
        return self._price
    @price.setter
    def price(self, value):
        if (not isinstance(value, (int, float))
                or isinstance(value, bool) or value <= 0):
            raise ValueError("Ціна абонемента має бути більшою за 0.")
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
        if (not isinstance(value, int) or isinstance(value, bool)
                or not 1 <= value <= 365):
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
            f"{self.__class__.__name__}(price={self.price}, days={self.days}, "
            f"timeout={self.timeout})"
        )
    def __add__(self, other):
        if isinstance(other, Membership):
            return self.calculate_final_price() + other.calculate_final_price()
        if isinstance(other, (int, float)) and not isinstance(other, bool):
            if other < 0:
                raise ValueError("Сервісний збір не може бути від'ємним.")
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
        timed_out = elapsed > self.timeout
        if timed_out:
            self._status = MembershipStatus.EXPIRED
            print("[TIME-OUT] Час використання перевищено.")
        elif exc_type is not None:
            self._status = MembershipStatus.EXPIRED
            print(f"[EXIT] Виявлено помилку: {exc_val}")
        else:
            print("[EXIT] Використання абонемента завершено.")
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
class MembershipManager:
    def __init__(self):
        self._memberships = []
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
def read_value(prompt, converter):
    while True:
        try:
            return converter(input(prompt))
        except ValueError:
            print("Помилка введення. Будь ласка, введіть значення правильного типу.")
def read_membership(membership_class, title):
    while True:
        print(f"\n--- Створення абонемента: {title} ---")
        price = read_value("Введіть ціну абонемента: ", float)
        days = read_value("Введіть термін дії абонемента (днів): ", int)
        try:
            return membership_class(price, days)
        except ValueError as error:
            print(f"Помилка: {error} Спробуйте ще раз.")
def main():
    print("=== СИСТЕМА УПРАВЛІННЯ СПОРТИВНИМ КЛУБОМ ===")
    manager = MembershipManager()
    basic = read_membership(BasicMembership, "Базовий")
    premium = read_membership(PremiumMembership, "Преміум")
    manager.add_membership(basic)
    manager.add_membership(premium)
    manager.show_all()
    print("\n--- РЯДКОВЕ ПРЕДСТАВЛЕННЯ (__str__) ---")
    print(basic)
    print("\n--- ПРЕДСТАВЛЕННЯ ДЛЯ РОЗРОБНИКА (__repr__) ---")
    print(repr(premium))
    print("\n--- СПИСОК ОБ'ЄКТІВ (__repr__) ---")
    print([basic, premium])
    print("\n--- ПЕРЕВАНТАЖЕННЯ ОПЕРАТОРІВ ---")
    print(f"Сума вартості двох абонементів: {basic + premium:.2f} грн")
    upgraded_basic = basic + 200
    print(f"Базовий абонемент + 200 грн: {upgraded_basic.get_info()}")
    print(f"Базовий дешевший за преміум: {basic < premium}")
    print(f"Абонементи однакові за ціною: {basic == premium}")
    print("\n--- ІТЕРАЦІЯ ВІД ДЕШЕВОГО ДО ДОРОЖЧОГО ---")
    for membership in manager:
        print(membership.get_info())
    print("\n--- ПЕРЕВІРКА TIME-OUT БЕЗ ПОМИЛКИ ---")
    with premium as active_membership:
        print(f"Використовується: {active_membership.get_info()}")
        time.sleep(premium.timeout + 0.2)
    print(f"Статус після Time-Out: {premium.status.value}")
    print("\n--- ПЕРЕВІРКА АВТОМАТИЧНОГО ЗАВЕРШЕННЯ ПРИ ПОМИЛЦІ ---")
    try:
        with basic as active_membership:
            print(f"Використовується: {active_membership.get_info()}")
            raise ValueError("Штучна помилка під час використання.")
    except ValueError as error:
        print(f"Обробка помилки: {error}")
    print(f"Статус після помилки: {basic.status.value}")

    print("\n=== ПРОГРАМУ ЗАВЕРШЕНО ===")
if __name__ == "__main__":
    main()
