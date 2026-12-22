from dataclasses import dataclass, field
from datetime import date, timedelta
from enum import Enum
from contextlib import contextmanager
import csv


class MembershipType(Enum):
    BASIC = "Базовий"
    PREMIUM = "Преміум"


class TrainingStatus(Enum):
    PLANNED = "Заплановане"
    COMPLETED = "Завершене"
    CANCELLED = "Скасоване"


class Membership:
    def __init__(self, price, days):
        self.price = price
        self.days = days
        self.start_date = date.today()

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
        if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= 365:
            raise ValueError("Тривалість абонемента має бути від 1 до 365 днів.")
        self._days = value

    @property
    def end_date(self):
        return self.start_date + timedelta(days=self.days)

    @property
    def membership_type(self):
        raise NotImplementedError

    def available_services(self):
        raise NotImplementedError

    def is_active(self):
        return self.start_date <= date.today() <= self.end_date

    def __lt__(self, other):
        if not isinstance(other, Membership):
            return NotImplemented
        return self.price < other.price


class BasicMembership(Membership):
    @property
    def membership_type(self):
        return MembershipType.BASIC

    def available_services(self):
        return ["Тренажерна зала"]


class PremiumMembership(Membership):
    @property
    def membership_type(self):
        return MembershipType.PREMIUM

    def available_services(self):
        return ["Тренажерна зала", "Басейн", "Сауна"]


@dataclass
class Member:
    name: str
    email: str
    membership: Membership

    def __post_init__(self):
        self.name = self.name.strip()
        if len(self.name) < 2:
            raise ValueError("Ім'я клієнта має містити щонайменше 2 символи.")
        if "@" not in self.email or "." not in self.email.split("@")[-1]:
            raise ValueError("Введіть коректну електронну адресу.")


@dataclass
class Trainer:
    name: str
    specialization: str

    def __post_init__(self):
        if len(self.name.strip()) < 2:
            raise ValueError("Ім'я тренера має містити щонайменше 2 символи.")
        if len(self.specialization.strip()) < 2:
            raise ValueError("Вкажіть спеціалізацію тренера.")


@dataclass
class TrainingSession:
    title: str
    trainer: Trainer
    session_date: date
    capacity: int
    status: TrainingStatus = TrainingStatus.PLANNED
    attendees: list = field(default_factory=list)

    def __post_init__(self):
        if len(self.title.strip()) < 2:
            raise ValueError("Назва тренування має містити щонайменше 2 символи.")
        if not isinstance(self.capacity, int) or isinstance(self.capacity, bool) or self.capacity < 1:
            raise ValueError("Кількість місць має бути додатним цілим числом.")

    def add_member(self, member):
        if self.status != TrainingStatus.PLANNED:
            raise ValueError("Запис можливий лише на заплановане тренування.")
        if len(self.attendees) >= self.capacity:
            raise ValueError("На тренуванні немає вільних місць.")
        if member not in self.attendees:
            self.attendees.append(member)


class SportClubManager:
    def __init__(self):
        self.members = []
        self.sessions = []

    def add_member(self, member):
        self.members.append(member)

    def add_session(self, session):
        self.sessions.append(session)

    def __iter__(self):
        return (member for member in self.members if member.membership.is_active())

    def expiring_memberships(self, days=7):
        if days < 0:
            raise ValueError("Кількість днів не може бути від'ємною.")
        today = date.today()
        limit = today + timedelta(days=days)
        for member in self.members:
            if today <= member.membership.end_date <= limit:
                yield member

    @contextmanager
    def attendance_registration(self, session):
        pending = []
        yield pending
        for member in pending:
            session.add_member(member)

    def export_csv(self, filename="attendance.csv"):
        with open(filename, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(["Тренування", "Тренер", "Дата", "Статус", "Кількість відвідувачів"])
            for session in self.sessions:
                writer.writerow([
                    session.title,
                    session.trainer.name,
                    session.session_date.isoformat(),
                    session.status.value,
                    len(session.attendees)
                ])


def check_setters(basic, premium):
    print("\n--- Перевірка некоректних даних ---")
    tests = [
        ("Від'ємна ціна", basic, "price", -100),
        ("Нульова ціна", premium, "price", 0),
        ("Завеликий термін", premium, "days", 500)
    ]

    for title, obj, attribute, value in tests:
        try:
            setattr(obj, attribute, value)
        except ValueError as error:
            print(title + ":", error)


def main():
    club = SportClubManager()

    try:
        print("=== Система управління спортивним клубом ===")

        name1 = input("Введіть ім'я першого клієнта: ")
        email1 = input("Введіть email першого клієнта: ")
        price1 = float(input("Введіть ціну базового абонемента: "))

        name2 = input("Введіть ім'я другого клієнта: ")
        email2 = input("Введіть email другого клієнта: ")
        price2 = float(input("Введіть ціну преміум абонемента: "))

        basic = BasicMembership(price1, 30)
        premium = PremiumMembership(price2, 30)

        member1 = Member(name1, email1, basic)
        member2 = Member(name2, email2, premium)
        club.add_member(member1)
        club.add_member(member2)

        trainer_name = input("Введіть ім'я тренера: ")
        specialization = input("Введіть спеціалізацію тренера: ")
        trainer = Trainer(trainer_name, specialization)

        session_title = input("Введіть назву тренування: ")
        session = TrainingSession(
            session_title, trainer, date.today() + timedelta(days=1), 10
        )
        club.add_session(session)

        with club.attendance_registration(session) as registration:
            registration.extend([member1, member2])

        print("\n--- Результати роботи програми ---")
        print("Кількість клієнтів:", len(club.members))

        for member in club:
            print(
                member.name, "-",
                member.membership.membership_type.value, "-",
                ", ".join(member.membership.available_services())
            )

        cheaper = min(basic, premium)
        print("Дешевший абонемент:", cheaper.membership_type.value)
        print("Кількість учасників тренування:", len(session.attendees))
        print(
            "Абонементи, термін яких скоро закінчується:",
            [member.name for member in club.expiring_memberships()]
        )

        print("Внутрішній стан абонемента:", vars(basic))
        club.export_csv()
        print("Статистику збережено у файлі attendance.csv")

        check_setters(basic, premium)

    except ValueError as error:
        print("Помилка введення або перевірки даних:", error)


if __name__ == "__main__":
    main()
