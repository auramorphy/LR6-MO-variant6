#include <iostream>
#include <string>

using namespace std;

struct route
{
    int number;
    string start_point;
    string end_point;
    double price;
    int time;
};

void input(route &r)
{
    cout << "Введите номер маршрута: ";
    cin >> r.number;
    cin.ignore();

    cout << "Введите начальный пункт: ";
    getline(cin, r.start_point);

    cout << "Введите конечный пункт: ";
    getline(cin, r.end_point);

    cout << "Введите стоимость проезда: ";
    cin >> r.price;

    cout << "Введите время в пути (мин): ";
    cin >> r.time;
}

void output(route r)
{
    cout << "Номер маршрута: " << r.number << endl;
    cout << "Начальный пункт: " << r.start_point << endl;
    cout << "Конечный пункт: " << r.end_point << endl;
    cout << "Стоимость проезда: " << r.price << endl;
    cout << "Время в пути: " << r.time << " мин" << endl;
}

void process(route r, double value)
{
    if (r.price > value)
        cout << "Номер маршрута: " << r.number << endl;
    else
        cout << "Маршрут " << r.number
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
            input(r1);

            cout << "\nВторой маршрут\n";
            input(r2);
            break;

        case 2:
            cout << "\nПервый маршрут\n";
            output(r1);

            cout << "\nВторой маршрут\n";
            output(r2);
            break;

        case 3:
            cout << "Введите стоимость для сравнения: ";
            cin >> value;

            cout << "\nРезультат:\n";
            process(r1, value);
            process(r2, value);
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
