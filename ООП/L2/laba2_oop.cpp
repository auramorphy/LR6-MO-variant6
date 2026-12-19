#include <iostream>
#include <string>
using namespace std;

// Базовый класс: нежилое здание
class Building
{
private:
    string address;

public:
    Building();
    Building(string a);
    ~Building();
    void input();
    void output();
    void info();
};

// Второй уровень: торговля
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

// Третий уровень: маркет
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

void Building::info()
{
    cout << "Нежилое здание находится по адресу: " << address << endl;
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

int main()
{
    setlocale(LC_ALL, "");

    Market ob1;
    Market ob2("ул. Ленина, 5", "Продукты", 4, "Центральный", 6);

    cout << "\n----- Ввод данных первого объекта -----" << endl;
    ob1.input();

    cout << "\n----- Первый объект -----" << endl;
    ob1.output();
    cout << "\nМетоды трех уровней:" << endl;
    ob1.Building::info(); // Метод первого уровня
    ob1.Trade::info();    // Метод второго уровня
    ob1.info();           // Метод третьего уровня

    cout << "\n----- Второй объект -----" << endl;
    ob2.output();
    cout << "\nМетоды трех уровней:" << endl;
    ob2.Building::info();
    ob2.Trade::info();
    ob2.info();

    return 0;
}
