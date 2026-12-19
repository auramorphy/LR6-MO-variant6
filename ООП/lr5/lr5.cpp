
#include <iostream>
#include <string>
using namespace std;

class SpiderMan;

// Первый базовый класс - человек
class Human
{
private:
    string name;

public:
    Human();
    Human(string n);
    ~Human();
    void input();
    void output();
    void talk();
    void info();

    friend class SpiderMan;
    friend void showPrivateData(const SpiderMan& ob);
};

// Второй базовый класс - способности паука
class SpiderPower
{
private:
    int webLength;

public:
    SpiderPower();
    SpiderPower(int w);
    ~SpiderPower();
    void input();
    void output();
    void shootWeb();
    void info();

    friend class SpiderMan;
    friend void showPrivateData(const SpiderMan& ob);
};

// Производный класс наследует два базовых класса
class SpiderMan : public Human, public SpiderPower
{
private:
    string city;
    string suitColor;

public:
    SpiderMan();
    SpiderMan(string n, int w, string c, string s);
    ~SpiderMan();
    void input();
    void output();
    void savePeople();
    void info();

    friend void showPrivateData(const SpiderMan& ob);
};

Human::Human()
{
    name = "Не указано";
    cout << "Конструктор Human без параметров" << endl;
}

Human::Human(string n)
{
    name = n;
    cout << "Конструктор Human с параметром" << endl;
}

Human::~Human()
{
    cout << "Деструктор Human" << endl;
}

void Human::input()
{
    cout << "Имя человека: ";
    getline(cin >> ws, name);
}

void Human::output()
{
    cout << "Имя человека: " << name << endl;
}

void Human::talk()
{
    cout << "Человек " << name << " умеет разговаривать" << endl;
}

void Human::info()
{
    cout << "Human: " << name << endl;
}

SpiderPower::SpiderPower()
{
    webLength = 0;
    cout << "Конструктор SpiderPower без параметров" << endl;
}

SpiderPower::SpiderPower(int w)
{
    webLength = w;
    cout << "Конструктор SpiderPower с параметром" << endl;
}

SpiderPower::~SpiderPower()
{
    cout << "Деструктор SpiderPower" << endl;
}

void SpiderPower::input()
{
    cout << "Дальность паутины (м): ";
    cin >> webLength;
}

void SpiderPower::output()
{
    cout << "Дальность паутины: " << webLength << " м" << endl;
}

void SpiderPower::shootWeb()
{
    cout << "Выстрел паутиной на " << webLength << " м" << endl;
}

void SpiderPower::info()
{
    cout << "SpiderPower: паутина на " << webLength << " м" << endl;
}

SpiderMan::SpiderMan() : Human(), SpiderPower()
{
    city = "Не указан";
    suitColor = "Не указан";
    cout << "Конструктор SpiderMan без параметров" << endl;
}

SpiderMan::SpiderMan(string n, int w, string c, string s) : Human(n), SpiderPower(w)
{
    city = c;
    suitColor = s;
    cout << "Конструктор SpiderMan с параметрами" << endl;
}

SpiderMan::~SpiderMan()
{
    cout << "Деструктор SpiderMan" << endl;
}

void SpiderMan::input()
{
    Human::input();
    SpiderPower::input();
    cout << "Город: ";
    getline(cin >> ws, city);
    cout << "Цвет костюма: ";
    getline(cin >> ws, suitColor);
}

void SpiderMan::output()
{
    Human::output();
    SpiderPower::output();
    cout << "Город: " << city << endl;
    cout << "Цвет костюма: " << suitColor << endl;
}

void SpiderMan::savePeople()
{
    cout << "Человек-паук спасает людей в городе " << city << endl;
}

void SpiderMan::info()
{
    cout << "SpiderMan: " << name << ", паутина " << webLength
         << " м, город " << city << ", костюм " << suitColor << endl;
}

// Функция является другом всех трёх классов и читает их закрытые поля
void showPrivateData(const SpiderMan& ob)
{
    cout << "Закрытые поля объекта SpiderMan:" << endl;
    cout << "Имя: " << ob.Human::name << endl;
    cout << "Дальность паутины: " << ob.SpiderPower::webLength << " м" << endl;
    cout << "Город: " << ob.city << endl;
    cout << "Цвет костюма: " << ob.suitColor << endl;
}

void menu()
{
    cout << "\n========== МЕНЮ ==========\n";
    cout << "1. Ввод данных первого объекта\n";
    cout << "2. Вывод данных двух объектов\n";
    cout << "3. Вызов уникальных методов\n";
    cout << "4. Вызов методов info\n";
    cout << "5. Вызов дружественной функции\n";
    cout << "0. Выход\n";
    cout << "Выберите пункт: ";
}

int main()
{
    setlocale(LC_ALL, "");

    SpiderMan ob1;
    SpiderMan ob2("Питер Паркер", 30, "Нью-Йорк", "Красно-синий");
    int punkt;

    do
    {
        menu();
        cin >> punkt;

        switch (punkt)
        {
        case 1:
            cout << "\nПервый объект\n";
            ob1.input();
            break;

        case 2:
            cout << "\nПервый объект\n";
            ob1.output();
            cout << "\nВторой объект\n";
            ob2.output();
            break;

        case 3:
            cout << "\nУникальные методы всех классов\n";
            ob1.talk();
            ob2.shootWeb();
            ob2.savePeople();
            break;

        case 4:
            cout << "\nПервый объект\n";
            ob1.Human::info();
            ob1.SpiderPower::info();
            ob1.info();
            cout << "\nВторой объект\n";
            ob2.Human::info();
            ob2.SpiderPower::info();
            ob2.info();
            break;

        case 5:
            cout << "\nПервый объект\n";
            showPrivateData(ob1);
            cout << "\nВторой объект\n";
            showPrivateData(ob2);
            break;

        case 0:
            cout << "Выход из программы" << endl;
            break;

        default:
            cout << "Такого пункта нет" << endl;
        }
    } while (punkt != 0);

    return 0;
}