import math

# Функция варианта 17
def f(x1, x2):
    return x1 * x2**2 * (1 - x1 - 2*x2)


# Область поиска повторена из лабораторной работы № 3
X1_MIN, X1_MAX = -2.0, 0.0
X2_MIN, X2_MAX = 0.0, 2.0

EPS = 0.05
X0 = [-1.5, 1.0]


def inside(point):
    return (X1_MIN <= point[0] <= X1_MAX and
            X2_MIN <= point[1] <= X2_MAX)


def project(point):
    return [
        min(max(point[0], X1_MIN), X1_MAX),
        min(max(point[1], X2_MIN), X2_MAX)
    ]


# Метод Хука-Дживса
def hooke_jeeves():
    x = X0[:]
    step = [0.5, 0.5]
    lam = 0.5
    alpha = 5
    iteration = 0

    while max(step) > EPS:
        iteration += 1
        base = x[:]
        y = x[:]

        # Исследующий поиск по координатам
        for i in range(2):
            plus = y[:]
            plus[i] += step[i]

            if inside(plus) and f(*plus) < f(*y):
                y = plus
            else:
                minus = y[:]
                minus[i] -= step[i]

                if inside(minus) and f(*minus) < f(*y):
                    y = minus

        # Поиск по образцу
        if f(*y) < f(*base):
            z0 = base[:]
            z1 = y[:]

            while True:
                z2 = [
                    z1[0] + lam * (z1[0] - z0[0]),
                    z1[1] + lam * (z1[1] - z0[1])
                ]

                if not inside(z2) or f(*z2) >= f(*z1):
                    break

                z0 = z1[:]
                z1 = z2[:]

            x = z1[:]
        else:
            # При отсутствии улучшения уменьшаем шаг
            step[0] /= alpha
            step[1] /= alpha

        if max(step) <= EPS:
            break

    return x, f(*x), iteration, step


# Метод Нелдера-Мида
def nelder_mead():
    n = 2
    scale = 0.5
    gamma = 2

    # Построение начального симплекса
    delta1 = scale * (math.sqrt(n + 1) + n - 1) / (n * math.sqrt(2))
    delta2 = scale * (math.sqrt(n + 1) - 1) / (n * math.sqrt(2))

    simplex = [
        X0[:],
        [X0[0] + delta2, X0[1] + delta1],
        [X0[0] + delta1, X0[1] + delta2]
    ]

    iteration = 0

    while iteration < 500:
        iteration += 1
        simplex.sort(key=lambda p: f(*p))

        best = simplex[0][:]
        middle = simplex[1][:]
        worst = simplex[2][:]

        # Центр тяжести двух лучших вершин
        center = [
            (best[0] + middle[0]) / 2,
            (best[1] + middle[1]) / 2
        ]

        # Отражение худшей вершины
        reflected = project([
            2 * center[0] - worst[0],
            2 * center[1] - worst[1]
        ])

        if f(*reflected) < f(*worst) and reflected not in simplex:
            simplex[2] = reflected[:]
        else:
            # Уменьшение симплекса вокруг лучшей вершины
            simplex[1] = [
                best[0] + (middle[0] - best[0]) / gamma,
                best[1] + (middle[1] - best[1]) / gamma
            ]
            simplex[2] = [
                best[0] + (worst[0] - best[0]) / gamma,
                best[1] + (worst[1] - best[1]) / gamma
            ]

        simplex.sort(key=lambda p: f(*p))

        # Проверяем размер симплекса
        d1 = math.dist(simplex[0], simplex[1])
        d2 = math.dist(simplex[0], simplex[2])
        diameter = max(d1, d2)

        if diameter <= EPS:
            break

    simplex.sort(key=lambda p: f(*p))
    best = simplex[0]
    return best, f(*best), iteration


if __name__ == "__main__":
    x, value, count, step = hooke_jeeves()
    print("МЕТОД ХУКА-ДЖИВСА")
    print("x1 =", round(x[0], 6))
    print("x2 =", round(x[1], 6))
    print("fmin =", round(value, 6))
    print("Итераций:", count)
    print("Итоговый шаг:", step)

    x, value, count = nelder_mead()
    print()
    print("МЕТОД НЕЛДЕРА-МИДА")
    print("x1 =", round(x[0], 6))
    print("x2 =", round(x[1], 6))
    print("fmin =", round(value, 6))
    print("Итераций:", count)
