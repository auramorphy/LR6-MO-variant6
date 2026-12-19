#include <iostream>
#include <string>
#include <iomanip>
#include <cmath>
using namespace std;

class route
{
private:
    int number;
    string startPoint;
    string endPoint;
    double price;
    int travelTime;

public:
    route()
    {
        number = 0;
        startPoint = "Не указан";
        endPoint = "Не указан";
        price = 0;
        travelTime = 0;
    }

    route(int n, string a, string b, double p, int t)
    {
        number = n;
        startPoint = a;
        endPoint = b;
        price = p;
        travelTime = t;
    }

    ~route() {}

    // Унарный метод: увеличение стоимости на 5%.
    route& operator++()
    {
        price = price * 1.05;
        return *this;
    }

    // Бинарный метод: сумма стоимости двух маршрутов.
    double operator+(const route& other) const
    {
        return price + other.price;
    }

    // Унарная дружественная функция: проверка стоимости > 2500.
    friend bool operator!(const route& ob)
    {
        return ob.price > 2500;
    }

    // Бинарная дружественная функция: сравнение времени в пути.
    friend bool operator>=(const route& a, const route& b)
    {
        return a.travelTime >= b.travelTime;
    }

    // Перегруженный оператор ввода.
    friend istream& operator>>(istream& in, route& ob)
    {
        int n, t;
        double p;
        string a, b;

        cout << "Номер маршрута: ";
        if (!(in >> n)) return in;
        cout << "Начальный пункт: ";
        getline(in >> ws, a);
        if (!in) return in;
        cout << "Конечный пункт: ";
        getline(in >> ws, b);
        if (!in) return in;
        cout << "Стоимость проезда (руб.): ";
        if (!(in >> p)) return in;
        cout << "Время в пути (мин.): ";
        if (!(in >> t)) return in;

        if (n <= 0 || a.empty() || b.empty() || !isfinite(p) || p < 0 || t <= 0)
        {
            in.setstate(ios::failbit);
            return in;
        }

        ob.number = n;
        ob.startPoint = a;
        ob.endPoint = b;
        ob.price = p;
        ob.travelTime = t;
        return in;
    }

    // Перегруженный оператор вывода.
    friend ostream& operator<<(ostream& out, const route& ob)
    {
        out << "Маршрут № " << ob.number << endl;
        out << "Откуда: " << ob.startPoint << endl;
        out << "Куда: " << ob.endPoint << endl;
        out << "Стоимость: " << fixed << setprecision(2) << ob.price << " руб." << endl;
        out << "Время в пути: " << ob.travelTime << " мин." << endl;
        return out;
    }
};

int main()
{
    setlocale(LC_ALL, "");
    route ob1, ob2;

    cout << "\nВведите первый маршрут:\n";
    if (!(cin >> ob1))
    {
        cout << "Ошибка ввода первого маршрута." << endl;
        return 1;
    }

    cout << "\nВведите второй маршрут:\n";
    if (!(cin >> ob2))
    {
        cout << "Ошибка ввода второго маршрута." << endl;
        return 1;
    }

    cout << "\n========== ИСХОДНЫЕ ДАННЫЕ ==========\n";
    cout << "Первый маршрут:\n" << ob1;
    cout << "\nВторой маршрут:\n" << ob2;

    cout << "\n========== ПЕРЕГРУЖЕННЫЕ ОПЕРАТОРЫ ==========\n";
    ++ob1;
    cout << "1. ++ob1 (увеличили цену первого маршрута на 5%):\n" << ob1;

    cout << "\n2. !ob1 (стоимость больше 2500 руб.): ";
    cout << (!ob1 ? "Да" : "Нет") << endl;

    cout << "3. ob1 + ob2 (сумма стоимости): "
         << (ob1 + ob2) << " руб." << endl;

    cout << "4. ob1 >= ob2 (время первого маршрута не меньше второго): ";
    cout << (ob1 >= ob2 ? "Да" : "Нет") << endl;

    return 0;
}
