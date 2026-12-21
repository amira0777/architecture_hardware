// Стенд ПК. Ввод — поток кодов АЦП. Вывод — журнал Serial.
// В stderr передаются состояния выходов для независимой проверки.
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <stdexcept>

constexpr int A0 = 14, LOW = 0, HIGH = 1, OUTPUT = 1;
uint32_t ticks = 0;
int stimulus, consumed, lamp = -1, frequency = -1;
bool configured[2] = {};

void require(bool ok) {
    if (!ok) throw std::logic_error("Unexpected I/O or timing");
}
uint32_t millis() { return ticks; }
void pinMode(int pin, int mode) {
    require((pin == 8 || pin == 9) && mode == OUTPUT);
    configured[pin - 8] = true;
}
void digitalWrite(int pin, int state) {
    require(pin == 9 && configured[1]);
    lamp = state;
}
void tone(int pin, int hz) {
    require(pin == 8 && configured[0]);
    frequency = hz;
}
void noTone(int pin) { tone(pin, 0); }
int analogRead(int pin) {
    require(pin == A0 && ++consumed == 1);
    return stimulus;
}

struct Port {
    void begin(int rate) { require(rate == 9600); }
    template<class T> void print(T value) { std::cout << value; }
    void print(float value, int digits) {
        std::cout << std::fixed << std::setprecision(digits) << value;
    }
    template<class T> void println(T value) { std::cout << value << '\n'; }
} Serial;

#include "monitor/monitor.ino"

int main(int argc, char**) {
    if (argc > 1) ticks = UINT32_MAX - 299;  // отдельный тест переполнения
    setup();
    require(lamp == 0 && frequency == 0);
    int reads = 0;
    while (std::cin >> stimulus) {
        require(stimulus >= 0 && stimulus < 1024);
        consumed = 0;
        ticks += 24;
        loop();
        require(consumed == 0);
        ++ticks;
        loop();
        require(consumed == 1);
        loop(); // второй вызов при том же времени
        std::cerr << lamp << ' ' << frequency << '\n';
        ++reads;
    }
    require(std::cin.eof() && reads > 0 && reads % 8 == 0);
}
