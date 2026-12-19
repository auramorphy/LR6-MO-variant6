
from math import sqrt


def f(x):
    return x**4 + x**2 + x + 1


def deleniye_popolam(a, b, iterations=None, eps=0.001):
    xm = (a + b) / 2
    k = 0
    while (iterations is not None and k < iterations) or (iterations is None and b - a > eps):
        length = b - a
        x1 = a + length / 4
        x2 = b - length / 4
        if f(x1) < f(xm):
            b = xm
            xm = x1
        elif f(x2) < f(xm):
            a = xm
            xm = x2
        else:
            a = x1
            b = x2
        k += 1
    return xm, f(xm), k


def zolotoe_sechenie(a, b, iterations=None, eps=0.001):
    tau = (3 - sqrt(5)) / 2
    k = 0
    while (iterations is not None and k < iterations) or (iterations is None and b - a > eps):
        x1 = a + tau * (b - a)
        x2 = b - tau * (b - a)
        if f(x1) <= f(x2):
            b = x2
        else:
            a = x1
        k += 1
    x = (a + b) / 2
    return x, f(x), k


def fibonachchi(a, b, eps=0.001):
    fib = [1, 1]
    while fib[-1] < 2 * (b - a) / eps:
        fib.append(fib[-1] + fib[-2])

    n = len(fib) - 1
    x1 = a + fib[n - 2] / fib[n] * (b - a)
    x2 = a + fib[n - 1] / fib[n] * (b - a)
    f1, f2 = f(x1), f(x2)

    for k in range(1, n - 1):
        if f1 <= f2:
            b = x2
            x2, f2 = x1, f1
            x1 = a + fib[n - k - 2] / fib[n - k] * (b - a)
            f1 = f(x1)
        else:
            a = x1
            x1, f1 = x2, f2
            x2 = a + fib[n - k - 1] / fib[n - k] * (b - a)
            f2 = f(x2)

    x = (a + b) / 2
    return x, f(x), n - 2


a, b = -1.0, 0.0
print('Лабораторная работа №1. Вариант 17')
print('f(x) = x^4 + x^2 + x + 1, интервал [-1; 0]')
print('\nСравнение с Excel (4 итерации):')
for name, method in [
    ('Деление пополам', deleniye_popolam),
    ('Золотое сечение', zolotoe_sechenie),
]:
    x, y, k = method(a, b, iterations=4)
    print(f'{name}: x = {x:.9f}, f(x) = {y:.9f}, итераций = {k}')

print('\nРешение методами Python (точность 0.001):')
for name, method in [
    ('Деление пополам', deleniye_popolam),
    ('Золотое сечение', zolotoe_sechenie),
    ('Фибоначчи', fibonachchi),
]:
    x, y, k = method(a, b, eps=0.001)
    print(f'{name}: x = {x:.9f}, f(x) = {y:.9f}, итераций = {k}')
