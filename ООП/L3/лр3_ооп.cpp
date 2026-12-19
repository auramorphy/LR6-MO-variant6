#include <iostream>
#include <string>
using namespace std;

// Базовый абстрактный класс: нежилое здание
class Building
{
private:
    string address;

public:
    Building();
    Building(string a);
    virtual ~Building();
    virtual void input();
    virtual void output();
    virtual void info() = 0;
};

// Производный класс: торговля
class Trade : public Building
{
private:
    string goods;
    int departments;

public:
    Trade();
    Trade(string a, string g, int d);
    ~Trade();
    void input();
    void output();
    void info();
};

// Производный класс: маркет
class Market : public Trade
{
private:
    string name;
    int cashRegisters;

public:
    Market();
    Market(string a, string g, int d, string n, int c);
    ~Market();
    void input();
    void output();
    void info();
};

Building::Building()
{
    address = "Не указан";
    cout << "Конструктор Building без параметров" << endl;
}

Building::Building(string a)
{
    address = a;
    cout << "Конструктор Building с параметром" << endl;
}

Building::~Building()
{
    cout << "Деструктор Building" << endl;
}

void Building::input()
{
    cout << "Адрес нежилого здания: ";
    getline(cin >> ws, address);
}

void Building::output()
{
    cout << "Адрес: " << address << endl;
}

Trade::Trade() : Building()
{
    goods = "Не указаны";
    departments = 0;
    cout << "Конструктор Trade без параметров" << endl;
}

Trade::Trade(string a, string g, int d) : Building(a)
{
    goods = g;
    departments = d;
    cout << "Конструктор Trade с параметрами" << endl;
}

Trade::~Trade()
{
    cout << "Деструктор Trade" << endl;
}

void Trade::input()
{
    Building::input();
    cout << "Вид товаров: ";
    getline(cin >> ws, goods);
    cout << "Количество отделов: ";
    cin >> departments;
}

void Trade::output()
{
    Building::output();
    cout << "Вид товаров: " << goods << endl;
    cout << "Количество отделов: " << departments << endl;
}

void Trade::info()
{
    cout << "Торговля товарами: " << goods
         << ", отделов: " << departments << endl;
}

Market::Market() : Trade()
{
    name = "Не указано";
    cashRegisters = 0;
    cout << "Конструктор Market без параметров" << endl;
}

Market::Market(string a, string g, int d, string n, int c) : Trade(a, g, d)
{
    name = n;
    cashRegisters = c;
    cout << "Конструктор Market с параметрами" << endl;
}

Market::~Market()
{
    cout << "Деструктор Market" << endl;
}

void Market::input()
{
    Trade::input();
    cout << "Название маркета: ";
    getline(cin >> ws, name);
    cout << "Количество касс: ";
    cin >> cashRegisters;
}

void Market::output()
{
    Trade::output();
    cout << "Название маркета: " << name << endl;
    cout << "Количество касс: " << cashRegisters << endl;
}

void Market::info()
{
    cout << "Маркет " << name << ", касс: " << cashRegisters << endl;
}

void menu()
{
    cout << "\n========== МЕНЮ ==========\n";
    cout << "1. Создать объект Trade\n";
    cout << "2. Создать объект Market\n";
    cout << "3. Ввод данных\n";
    cout << "4. Вывод данных\n";
    cout << "5. Вызов виртуального метода info\n";
    cout << "6. Удалить объект\n";
    cout << "0. Выход\n";
    cout << "Выберите пункт: ";
}

int main()
{
    setlocale(LC_ALL, "");

    Building *ob = nullptr;
    int punkt;

    do
    {
        menu();
        cin >> punkt;

        switch (punkt)
        {
        case 1:
            if (ob != nullptr)
            {
                delete ob;
                ob = nullptr;
            }
            ob = new Trade();
            break;

        case 2:
            if (ob != nullptr)
            {
                delete ob;
                ob = nullptr;
            }
            ob = new Market();
            break;

        case 3:
            if (ob != nullptr)
            {
                ob->input();
            }
            else
            {
                cout << "Сначала создайте объект" << endl;
            }
            break;

        case 4:
            if (ob != nullptr)
            {
                ob->output();
            }
            else
            {
                cout << "Сначала создайте объект" << endl;
            }
            break;

        case 5:
            if (ob != nullptr)
            {
                ob->info();
            }
            else
            {
                cout << "Сначала создайте объект" << endl;
            }
            break;

        case 6:
            if (ob != nullptr)
            {
                delete ob;
                ob = nullptr;
                cout << "Объект удалён" << endl;
            }
            else
            {
                cout << "Объект ещё не создан" << endl;
            }
            break;

        case 0:
            if (ob != nullptr)
            {
                delete ob;
                ob = nullptr;
            }
            cout << "Выход из программы" << endl;
            break;

        default:
            cout << "Такого пункта нет" << endl;
        }
    } while (punkt != 0);

    return 0;
}
