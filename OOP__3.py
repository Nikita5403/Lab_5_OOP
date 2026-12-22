from enum import Enum
class MembershipType(Enum):
    BASIC = "Базовий"
    PREMIUM = "Преміум"
class Membership:
    def __init__(self, price: float, days: int):
        self.price = price
        self.days = days
    @property
    def price(self):
        return self._price
    @price.setter
    def price(self, value):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or value <= 0:
            raise ValueError("Ціна абонемента має бути більшою за 0.")
        self._price = float(value)
    @property
    def days(self):
        return self._days
    @days.setter
    def days(self, value):
        self._validate_duration(value)
        self._days = value
    def _validate_duration(self, value):
        if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= 365:
            raise ValueError("Тривалість має бути від 1 до 365 днів.")
    @property
    def membership_type(self):
        raise NotImplementedError
    def calculate_final_price(self):
        return self.price
    def get_info(self):
        return (f"{self.membership_type.value} абонемент | {self.days} днів | "
                f"{self.calculate_final_price():.2f} грн")
    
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
        return (f"[PREMIUM] {super().get_info()} | "
                f"Послуги: тренажерна зала, басейн, сауна")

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
        for membership in self._memberships:
            print(membership.get_info())
def read_value(prompt, converter):
    while True:
        try:
            return converter(input(prompt))
        except ValueError as error:
            print(f"Помилка введення: {error}. Спробуйте ще раз.")
def main():
    print("=== СИСТЕМА УПРАВЛІННЯ СПОРТИВНИМ КЛУБОМ ===")
    manager = MembershipManager()

    basic_price = read_value("Введіть ціну базового абонемента: ", float)
    basic_days = read_value("Введіть термін базового абонемента (днів): ", int)
    premium_price = read_value("Введіть ціну преміум-абонемента: ", float)
    premium_days = read_value("Введіть термін преміум-абонемента (днів, мінімум 30): ", int)
    try:
        basic = BasicMembership(basic_price, basic_days)
        premium = PremiumMembership(premium_price, premium_days)
        manager.add_membership(basic)
        manager.add_membership(premium)
        manager.show_all()

        print("\n--- АРХІТЕКТУРНИЙ КРАШ-ТЕСТ ---")
        print("Спроба створити преміум-абонемент на 10 днів:")
        PremiumMembership(500, 10)
    except ValueError as error:
        print(f"Краш-тест спрацював: {error}")
if __name__ == "__main__":
    main()
