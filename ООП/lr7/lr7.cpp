#include <iostream>
using namespace std;

// Шаблон заполнения массива.
template <class T>
bool input(T a[], int n)
{
    for (int i = 0; i < n; i++)
        if (!(cin >> a[i]))
            return false;
    return true;
}

// Шаблон вывода массива.
template <class T>
void output(const T a[], int n)
{
    for (int i = 0; i < n; i++)
        cout << a[i] << " ";
    cout << endl;
}

// Проверка строгого убывания элементов.
template <class T>
bool descending(const T a[], int n)
{
    for (int i = 1; i < n; i++)
        if (a[i - 1] <= a[i])
            return false;
    return true;
}

int main()
{
    int n;
    int a[100];
    double b[100];
    char c[100];

    cout << "Введите размер массивов (1-100): ";
    if (!(cin >> n) || n < 1 || n > 100)
    {
        cout << "Ошибка размера массива" << endl;
        return 1;
    }

    cout << "\nВведите элементы массива int: ";
    if (!input(a, n))
    {
        cout << "Ошибка ввода" << endl;
        return 1;
    }
    cout << "Массив int: ";
    output(a, n);
    cout << "По убыванию: " << (descending(a, n) ? "Да" : "Нет") << endl;

    cout << "\nВведите элементы массива double: ";
    if (!input(b, n))
    {
        cout << "Ошибка ввода" << endl;
        return 1;
    }
    cout << "Массив double: ";
    output(b, n);
    cout << "По убыванию: " << (descending(b, n) ? "Да" : "Нет") << endl;

    cout << "\nВведите элементы массива char: ";
    if (!input(c, n))
    {
        cout << "Ошибка ввода" << endl;
        return 1;
    }
    cout << "Массив char: ";
    output(c, n);
    cout << "По убыванию: " << (descending(c, n) ? "Да" : "Нет") << endl;

    return 0;
}
