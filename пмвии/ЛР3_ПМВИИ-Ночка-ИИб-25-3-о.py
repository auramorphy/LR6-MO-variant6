import math
import random

def f(x1, x2):
    return x1 * x2**2 * (1 - x1 - 2*x2)


# Создание координат сетки
def make_values(a, b, step):
    count = int(round((b - a) / step))
    return [round(a + i * step, 10) for i in range(count + 1)]


# Новая область вокруг найденной точки.
# Если точка находится на границе, область сдвигается внутрь допустимого интервала.
def new_interval(center, old_step, low, high):
    left = center - old_step / 2
    right = center + old_step / 2

    if left < low:
        left = low
        right = min(low + old_step, high)

    if right > high:
        right = high
        left = max(high - old_step, low)

    return left, right


# Метод поиска по координатной сетке
def coordinate_grid_search():
    a1, b1 = -2.0, 0.0
    a2, b2 = 0.0, 2.0

    step = 1.0
    alpha = 10
    eps = 0.005

    previous_min = f(a1, a2)
    iteration = 0
    total_points = 0

    print("МЕТОД ПОИСКА ПО КООРДИНАТНОЙ СЕТКЕ")

    while True:
        x1_values = make_values(a1, b1, step)
        x2_values = make_values(a2, b2, step)

        # Проверяем все узлы текущей сетки
        best_f = float("inf")
        best_x1 = None
        best_x2 = None

        for x1 in x1_values:
            for x2 in x2_values:
                value = f(x1, x2)
                if value < best_f:
                    best_f = value
                    best_x1 = x1
                    best_x2 = x2

        iteration += 1
        points = len(x1_values) * len(x2_values)
        total_points += points
        difference = abs(previous_min - best_f)

        print(
            f"Итерация {iteration}: шаг = {step:.3f}, "
            f"точек = {points}, x1 = {best_x1:.6f}, "
            f"x2 = {best_x2:.6f}, f = {best_f:.9f}, "
            f"разница = {difference:.9f}"
        )

        # Проверяем условие окончания
        if difference <= eps:
            break

        previous_min = best_f

        # Сужаем область поиска и уменьшаем шаг в alpha раз
        a1, b1 = new_interval(best_x1, step, -2.0, 0.0)
        a2, b2 = new_interval(best_x2, step, 0.0, 2.0)
        step = step / alpha

    print(f"Итог: x1 = {best_x1:.9f}, x2 = {best_x2:.9f}")
    print(f"Минимум функции = {best_f:.9f}")
    print(f"Всего итераций = {iteration}, точек = {total_points}")
    return best_x1, best_x2, best_f


# Метод случайного поиска
def random_search():
    a1, b1 = -2.0, 0.0
    a2, b2 = 0.0, 2.0
    eps = 0.005
    probability = 0.95

    # Площадь всей области поиска
    volume = (b1 - a1) * (b2 - a2)

    # Площадь малой области около точки минимума
    delta_volume = (2 * eps)     ** 2
    rho = delta_volume / volume

    # Число испытаний по формуле из методички
    n = math.floor(math.log(1 - probability) / math.log(1 - rho)) + 1

    random.seed(17)
    best_f = float("inf")
    best_x1 = None
    best_x2 = None

    for i in range(n):
        # Случайная точка внутри заданной области
        x1 = random.uniform(a1, b1)
        x2 = random.uniform(a2, b2)
        value = f(x1, x2)

        if value < best_f:
            best_f = value
            best_x1 = x1
            best_x2 = x2

    print("\nМЕТОД СЛУЧАЙНОГО ПОИСКА")
    print(f"Вероятность P = {probability}")
    print(f"Объем области V = {volume:.6f}")
    print(f"Малая область ΔV = {delta_volume:.6f}")
    print(f"ρ = {rho:.9f}")
    print(f"Число испытаний N = {n}")
    print(f"Итог: x1 = {best_x1:.9f}, x2 = {best_x2:.9f}")
    print(f"Минимум функции = {best_f:.9f}")
    return best_x1, best_x2, best_f


if __name__ == "__main__":
    print("f(x1, x2) = x1 * x2^2 * (1 - x1 - 2*x2)")
    print("Область: x1 от -2 до 0; x2 от 0 до 2")
    print("Точность eps = 0.005\n")

    coordinate_grid_search()
    random_search()
