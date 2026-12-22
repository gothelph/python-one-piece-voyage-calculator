import argparse
from decimal import Decimal, InvalidOperation, ROUND_CEILING


def bounded_int(low: int, high: int):
    def parse(value: str) -> int:
        try:
            number = int(value)
        except ValueError as error:
            raise argparse.ArgumentTypeError("нужно целое число") from error
        if not low <= number <= high:
            raise argparse.ArgumentTypeError(f"введите число от {low} до {high}")
        return number
    return parse


def quantity(value: str) -> Decimal:
    try:
        amount = Decimal(value.replace(",", "."))
    except InvalidOperation as error:
        raise argparse.ArgumentTypeError("нужно десятичное число") from error
    if not amount.is_finite() or not 0 <= amount <= 10_000_000:
        raise argparse.ArgumentTypeError("допустимо от 0 до 10000000")
    if amount.as_tuple().exponent < -3:
        raise argparse.ArgumentTypeError("допустимо до трёх знаков после запятой")
    return amount


def supply(crew: int, days: int, rate: Decimal, reserve: int, stock: Decimal):
    daily = crew * rate * (Decimal(100 + reserve) / 100)
    needed = daily * days
    shortage = max(Decimal(0), needed - stock)
    return needed, shortage, int(stock // daily)


def measure(amount: Decimal) -> str:
    rounded = amount.quantize(Decimal("0.01"), rounding=ROUND_CEILING)
    return f"{rounded:f}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Ван-Пис — запасы для плавания по Гранд-Лайну.")
    parser.add_argument("crew", type=bounded_int(1, 1000), help="число человек")
    parser.add_argument("days", type=bounded_int(1, 365), help="плановая длительность плавания")
    parser.add_argument("--water-rate", type=quantity, default=Decimal("3"),
                        help="литров воды на человека в день")
    parser.add_argument("--food-rate", type=quantity, default=Decimal("0.8"),
                        help="кг еды на человека в день")
    parser.add_argument("--water-stock", type=quantity, default=Decimal(0), help="литров воды на борту")
    parser.add_argument("--food-stock", type=quantity, default=Decimal(0), help="кг еды на борту")
    parser.add_argument("--reserve", type=bounded_int(0, 100), default=20, help="резерв в процентах")
    args = parser.parse_args()

    if args.water_rate <= 0 or args.food_rate <= 0:
        parser.error("суточные нормы воды и еды должны быть больше нуля")

    water = supply(args.crew, args.days, args.water_rate, args.reserve, args.water_stock)
    food = supply(args.crew, args.days, args.food_rate, args.reserve, args.food_stock)

    print("Запасы для плавания по Гранд-Лайну")
    print(f"Вода — нужно {measure(water[0])} л, пополнить {measure(water[1])} л.")
    print(f"Еда — нужно {measure(food[0])} кг, пополнить {measure(food[1])} кг.")
    print(f"Текущих запасов с учётом резерва хватит на полных дней — {min(water[2], food[2])}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
