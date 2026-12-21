# Практические задания по BIOS/UEFI

| ФИО | Амирастанов Аллахверди |
| :--- | :--- |
| Группа | РПО/1 |
| Дисциплина | Архитектура аппаратных средств |

## Что внутри

В девяти заданиях рассмотрены настройки процессора, защиты, загрузки и питания в BIOS/UEFI ThinkPad T14s Gen 4. В таблице под отчётом указано, какие действия удалось подтвердить по снимкам и при повторной проверке меню.

[Отчёт за 19 ноября](./report.md) · [Снимки по заданиям](./screens) · [Симулятор ThinkPad T14s Gen 4](https://download.lenovo.com/bsco/index.html#/graphicalsimulator/ThinkPad%20T14s%20Gen%204%20(21F6,21F7))

## Уточнения к отчёту

На снимке главного экрана указан тип машины 21F6 и версия BIOS N3PET12W. По этим полям выбрана модель для повторной проверки в симуляторе Lenovo. Первоначальный текст отчёта сохранён.

| Задание | Что подтверждают материалы |
| :--- | :--- |
| [1. Виртуализация](./screens/task01_cpu.png) | На снимке CPU видна многопоточность Hyper-Threading. Для проверки виртуализации отдельно открыт раздел `Security → Virtualization` той же модели. У Intel Virtualization Technology и VT-d в симуляторе стоит `On`. |
| [2. TPM](./screens/task02_tpm.png) | Включён модуль TPM 2.0. В [справке Microsoft](https://learn.microsoft.com/en-us/windows/security/operating-system-security/data-protection/bitlocker/faq) описана также работа BitLocker без TPM с ключом запуска на USB при поддержке прошивки. |
| [3. Питание](./screens/task03_no_power.png) | Показано меню `Config → Power`. Параметр включения при подключении адаптера `Power On with AC Attach` имеет значение `Off`. Выбора между тремя режимами After Power Loss на этом экране нет. |
| [4. Secure Boot](./screens/task04_secure_boot.png) | На вкладке Security значение `Off`, а на снимке Main в задаче 8 — `On`. Снимки показывают два состояния, по ним нельзя проверить порядок переключения. |
| [5. Startup](./screens/task05_fastboot.png) | На экране видны `Boot Mode → Quick`, доступное меню F12 и выключенная блокировка порядка загрузки. Отдельная настройка Fast Boot со значением Disabled не показана. |
| [6. Пароль включения](./screens/task06_password.png) | Показана заполненная форма до сохранения. Учебный пример виден открытым текстом и непригоден как действующий пароль. |
| [7. Режим контроллера](./screens/task07_no_storage.png) | В Config отсутствует пункт Storage. [Ошибка 0x7B](https://learn.microsoft.com/en-us/windows/client-management/troubleshoot-inaccessible-boot-device) возможна при несовместимости режима с драйвером, но не обязательна при каждом переключении. |
| [8. Журнал](./screens/task08_no_eventlog.png) | Внизу Main есть строка BIOS Event log. Записи недоступны из-за ограничения симулятора. Факт очистки журнала не установлен. |
| [9. Сброс](./screens/task09_defaults.png) | Показано предупреждение полного сброса в Security с выделенной кнопкой `No`. Снимок не демонстрирует загрузку стандартных параметров через Restart. |

**Важно для задачи 9.** Lenovo различает [возврат стандартных настроек](https://download.lenovo.com/pccbbs/pubs/t14_p14s_gen4_t16_p16s_gen2/ug/html_en/en/Customize_BIOS_Defaults.html) и [полный сброс с удалением данных](https://download.lenovo.com/pccbbs/pubs/t14_p14s_gen4_t16_p16s_gen2/ug/html_en/en/Reset_system_to_factory_defaults.html). Вывод об автоматическом отключении Absolute Persistence из снимка не следует.
