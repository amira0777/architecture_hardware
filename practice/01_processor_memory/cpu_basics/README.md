# Рабочий цикл и устройство процессора

| ФИО | Амирастанов Аллахверди |
| :--- | :--- |
| Группа | РПО/1 |
| Дисциплина | Архитектура аппаратных средств |

## Описание работы

Первый конспект описывает выполнение команды и обработку прерываний. Второй посвящён регистрам, АЛУ, устройству управления и архитектуре Intel 8086.

[Рабочий цикл](./report_01.md) · [Устройство процессора](./report_02.md) · [Схемы](./screens/)

## К схемам и обозначениям

* Двухадресная команда на [схеме](./screens/command_format_example.png) содержит код операции и адреса обоих операндов.
* По [подробной схеме АЛУ](./screens/ALU_detailed.png) флаг «Дел/0» находится в разряде 7. Разряд 8 занят сигналом занятости ZАЛУ. Поэтому диапазон 3–7 для проверки исключений указан верно.
* В разделе об Intel 8086 приведены также [расширения более поздних поколений x86](https://www.intel.com/content/www/us/en/support/articles/000005779/wireless.html). Относить инструкции MMX и регистры XMM к исходному 8086 нельзя.

## Материалы занятий

* [Рабочий цикл и прерывания](./presentations/CPU.pptx) · [Источник](https://github.com/VMGavrilov/hardware_architectures/blob/30114edb3167d5b8e4686f18f505e0d70271f6f9/practice/01_processor_memory/cpu_basics/presentations/CPU.pptx)
* [Организация процессора](./presentations/CPU_theory.ppt) · [Источник](https://github.com/VMGavrilov/hardware_architectures/blob/30114edb3167d5b8e4686f18f505e0d70271f6f9/practice/01_processor_memory/cpu_basics/presentations/CPU_theory.ppt)
