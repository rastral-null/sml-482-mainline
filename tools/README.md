# Tools

Вспомогательные скрипты для bring-up и reverse-engineering SML-482 HD Base.
Запускаются из корня репозитория (пути относительные).

## uart/

Работа с последовательной консолью CFE / ядра (`/dev/ttyUSB0`, 115200 8N1).

| Скрипт | Назначение |
| :-- | :-- |
| `uart-boot.py` | Загрузка из flash через CFE + захват лога (через pyserial) |
| `uart-boot2.py` | То же, но на termios (без pyserial) |
| `uart-cmd.py` | Отправка команд в CFE и захват ответа |
| `uart-probe.py` | Прослушивание UART + периодический CR для вызова промпта |
| `uart-probe.sh` | То же через picocom + FIFO |
| `uart-quick.py` | Ctrl-C + команда CFE, живой вывод |
| `uart-raw.py` | Сырой termios-консоль без pyserial |

## net/

Сетевая инфраструктура для загрузки по TFTP и доступа к корневой оболочке.

| Скрипт | Назначение |
| :-- | :-- |
| `tftp-server.py` | Минимальный read-only TFTP-сервер (RFC1350) |
| `telnet-run.py` | Telnet-клиент к корневой оболочке приставки |
| `catch-server.py` | HTTP-приёмник для заливки дампов в `dumps/` |

## dump/

Снятие образов NAND/MTD с работающей приставки.

| Скрипт | Назначение |
| :-- | :-- |
| `mtd-dump.py` | Дамп MTD-устройства по telnet (бинарный поток) |
| `hexdump-dump.py` | Дамп MTD как hex-текст (pty-safe) с проверкой md5 |
| `dump-all.sh` | Снять все партиции (`macadr`, `nvram`, `branding`, `ro_kernel`, `env`, `bsec`, `kernel`) |

## rootfs/

Сборка корневой ФС / initramfs.

| Файл | Назначение |
| :-- | :-- |
| `assemble-rootfs.py` | Собрать Debian mipsel rootfs из скачанных `.deb` |
| `initramfs.spec` | Спецификация для `usr/gen_init_cpio` |
| `devtable.txt` | Таблица устройств для `genext2fs` |

## vendor/

Разбор вендорной прошивки / дампов.

| Скрипт | Назначение |
| :-- | :-- |
| `coldboot-recon.py` | Cold-boot автопилот: CFE + ядро + recon-команды |
| `kallsyms_get.py` | Снять `/proc/kallsyms` вендорного ядра по UART |
| `vendor-dump.py` | Снять вендорные регистры (genet) по telnet |
