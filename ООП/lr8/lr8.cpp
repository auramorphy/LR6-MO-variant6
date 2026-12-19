#include <iostream>
#include <iomanip>
#include <cmath>
#include <string>
#include <limits>
using namespace std;

class Parallelogram
{
private:
    double d1, d2, beta;
    string color;

public:
    // Ввод и проверка данных.
    void input()
    {
        cout << "Первая диагональ: ";
        if (!(cin >> d1))
            throw "Ошибка ввода первой диагонали";
        if (!isfinite(d1) || d1 <= 0)
            throw "Первая диагональ должна быть положительной";

        cout << "Вторая диагональ: ";
        if (!(cin >> d2))
            throw "Ошибка ввода второй диагонали";
        if (!isfinite(d2) || d2 <= 0)
            throw "Вторая диагональ должна быть положительной";

        cout << "Угол между диагоналями (градусы): ";
        if (!(cin >> beta))
            throw "Ошибка ввода угла";
        if (!isfinite(beta) || beta <= 0 || beta >= 180)
            throw "Угол должен быть больше 0 и меньше 180";

        cin.ignore(numeric_limits<streamsize>::max(), '\n');
        cout << "Цвет: ";
        if (!getline(cin, color))
            throw "Ошибка ввода цвета";
        if (color.find_first_not_of(" \t\r") == string::npos)
            throw "Цвет не может быть пустым";
    }

    // Вычисление и форматированный вывод площади.
    void area() const
    {
        const double pi = acos(-1.0);
        double s = 0.5 * d1 * d2 * sin(beta * pi / 180);
        if (!isfinite(s))
            throw "Ошибка вычисления площади";

        cout << "Цвет: " << color << endl;
        cout << "Площадь: " << left << fixed << setprecision(5)
             << setfill('"') << setw(18) << s << setfill(' ') << endl;
    }
};

int main()
{
    Parallelogram ob;
    cout << "========== ЛР8. ВАРИАНТ 17 ==========" << endl;

    try
    {
        ob.input();
        ob.area();
    }
    catch (const char* error)
    {
        cout << "Ошибка: " << error << endl;
        return 1;
    }

    return 0;
}
