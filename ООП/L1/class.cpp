#include <iostream>
#include <string>

using namespace std;

class route
{
private:
    int number;
    string start_point;
    string end_point;
    double price;
    int time;

public:
    route()
    {
        number = 0;
        price = 0;
        time = 0;
    }

    void input();
    void output();
    void process(double value);
};

void route::input()
{
    cout << "Введите номер маршрута: ";
    cin >> number;
    cin.ignore();

    cout << "Введите начальный пункт: ";
    getline(cin, start_point);

    cout << "Введите конечный пункт: ";
    getline(cin, end_point);

    cout << "Введите стоимость проезда: ";
    cin >> price;

    cout << "Введите время в пути (мин): ";
    cin >> time;
}

void route::output()
{
    cout << "Номер маршрута: " << number << endl;
    cout << "Начальный пункт: " << start_point << endl;
    cout << "Конечный пункт: " << end_point << endl;
    cout << "Стоимость проезда: " << price << endl;
    cout << "Время в пути: " << time << " мин" << endl;
}

void route::process(double value)
{
    if (price > value)
        cout << "Номер маршрута: " << number << endl;
    else
        cout << "Маршрут " << number
             << " не подходит по условию" << endl;
}

void menu()
{
    cout << "\n========== МЕНЮ ==========\n";
    cout << "1. Ввод данных\n";
    cout << "2. Вывод данных\n";
    cout << "3. Обработка данных\n";
    cout << "0. Выход\n";
    cout << "Выберите пункт: ";
}

int main()
{
    setlocale(LC_ALL, "");

    route r1, r2;
    int punkt;
    double value;

    do
    {
        menu();
        cin >> punkt;

        switch (punkt)
        {
        case 1:
            cout << "\nПервый маршрут\n";
            r1.input();

            cout << "\nВторой маршрут\n";
            r2.input();
            break;

        case 2:
            cout << "\nПервый маршрут\n";
            r1.output();

            cout << "\nВторой маршрут\n";
            r2.output();
            break;

        case 3:
            cout << "Введите стоимость для сравнения: ";
            cin >> value;

            cout << "\nРезультат:\n";
            r1.process(value);
            r2.process(value);
            break;

        case 0:
            cout << "Выход из программы\n";
            break;

        default:
            cout << "Такого пункта нет\n";
        }

    } while (punkt != 0);

    return 0;
}
