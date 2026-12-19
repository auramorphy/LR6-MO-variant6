from math import sqrt


def f(x):
    return x**4 + x**2 + x + 1


def df(x):
    return 4*x**3 + 2*x + 1


def kvadratichnaya(a=-1.0, dx=0.5, iterations=None, eps1=0.001, eps2=0.001):
    x1 = a
    x2 = x1 + dx
    x3 = x1 + 2 * dx if f(x1) > f(x2) else x1 - dx
    x1, x2, x3 = sorted((x1, x2, x3))
    k = 0

    while True:
        f1, f2, f3 = f(x1), f(x2), f(x3)
        a1 = (f2 - f1) / (x2 - x1)
        a2 = ((f3 - f1) / (x3 - x1) - a1) / (x3 - x2)
        x = (x1 + x2) / 2 - a1 / (2 * a2)
        y = f(x)
        k += 1

        if iterations is not None and k >= iterations:
            return x, y, k
        if iterations is None and abs((f2 - y) / y) < eps1 and abs((x2 - x) / x) < eps2:
            return x, y, k

        if x < x2:
            if y < f2:
                x1, x2, x3 = x1, x, x2
            else:
                x1, x2, x3 = x, x2, x3
        else:
            if y < f2:
                x1, x2, x3 = x2, x, x3
            else:
                x1, x2, x3 = x1, x2, x


def kubicheskaya(x0=-1.0, dx=0.25, iterations=None, eps1=0.001, eps2=0.001):
    x_prev = x0
    k_search = 0
    direction = 1 if df(x0) < 0 else -1
    while True:
        x_next = x_prev + direction * (2**k_search) * dx
        if df(x_prev) * df(x_next) <= 0:
            break
        x_prev = x_next
        k_search += 1

    x1, x2 = sorted((x_prev, x_next))
    k = 0
    while True:
        f1, f2 = f(x1), f(x2)
        g1, g2 = df(x1), df(x2)
        z = 3 * (f1 - f2) / (x2 - x1) + g1 + g2
        omega = sqrt(z**2 - g1 * g2)
        mu = (g2 + omega - z) / (g2 - g1 + 2 * omega)
        x = x2 - mu * (x2 - x1)
        y = f(x)
        gx = df(x)
        k += 1

        if iterations is not None and k >= iterations:
            return x, y, k
        if iterations is None and abs(gx) <= eps1 and abs((x - x1) / x) <= eps2:
            return x, y, k

        if gx * g1 <= 0:
            x2 = x
        else:
            x1 = x


def deleniye_popolam(a, b, eps=0.001):
    xm = (a + b) / 2
    k = 0
    while b - a > eps:
        x1 = a + (b - a) / 4
        x2 = b - (b - a) / 4
        if f(x1) < f(xm):
            b, xm = xm, x1
        elif f(x2) < f(xm):
            a, xm = xm, x2
        else:
            a, b = x1, x2
        k += 1
    return xm, f(xm), k


def zolotoe_sechenie(a, b, eps=0.001):
    tau = (3 - sqrt(5)) / 2
    k = 0
    while b - a > eps:
        x1 = a + tau * (b - a)
        x2 = b - tau * (b - a)
        if f(x1) <= f(x2):
            b = x2
        else:
            a = x1
        k += 1
    x = (a + b) / 2
    return x, f(x), k


print('Лабораторная работа №2, вариант 17')
print('f(x) = x^4 + x^2 + x + 1; исходный интервал [-1; 0]')
print('\nРезультаты после 3 итераций (сравнение с Excel):')
for name, method in [('Квадратичная аппроксимация', kvadratichnaya),
                     ('Кубическая аппроксимация', kubicheskaya)]:
    x, y, k = method(iterations=3)
    print(f'{name}: x = {x:.9f}, f(x) = {y:.9f}, итераций = {k}')

print('\nПоиск до выполнения условий точности (eps1 = eps2 = 0.001):')
for name, method in [('Квадратичная аппроксимация', kvadratichnaya),
                     ('Кубическая аппроксимация', kubicheskaya)]:
    x, y, k = method()
    print(f'{name}: x = {x:.9f}, f(x) = {y:.9f}, итераций = {k}')

print('\nСравнение с лабораторной работой №1 (eps = 0.001):')
for name, method in [('Деление пополам', deleniye_popolam),
                     ('Золотое сечение', zolotoe_sechenie)]:
    x, y, k = method(-1.0, 0.0)
    print(f'{name}: x = {x:.9f}, f(x) = {y:.9f}, итераций = {k}')
