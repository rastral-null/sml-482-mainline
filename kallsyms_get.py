import serial
import time
import sys
import os

# --- НАСТРОЙКИ ---
PORT = '/dev/ttyUSB0'       # Твой порт (в Windows может быть COM3)
BAUD = 115200               # Скорость UART (из твоих логов)
OUTPUT_FILE = 'kallsyms_sml' # Имя файла для сохранения
# ----------------

def main():
    print(f"[*] Открываю порт {PORT} на скорости {BAUD}...")
    try:
        ser = serial.Serial(PORT, BAUD, timeout=1)
    except Exception as e:
        print(f"[!] Ошибка открытия порта: {e}")
        print("Убедись, что UART подключен, и у тебя есть права (например, sudo).")
        sys.exit(1)

    print("[*] Отправляю Enter, чтобы разбудить консоль...")
    ser.write(b'\n')
    time.sleep(1)

    # Очищаем буфер от мусора, который мог накопиться до запуска
    ser.reset_input_buffer()

    print("[*] Отправляю команду: cat /proc/kallsyms > /tmp/kallsyms.txt && echo '---DONE---'")
    # Мы не просто делаем cat в консоль, мы сохраняем в файл, а потом говорим "DONE",
    # чтобы скрипт понял, когда остановиться. Это в 100 раз быстрее, чем ловить весь вывод в UART.
    
    # ВАЖНО: Если ты хочешь именно ВЫВОД В КОНСОЛЬ (медленно), замени команду на:
    # cmd = "cat /proc/kallsyms\n"
    # Но лучше сначала сохранить в файл на самой приставке, а потом забрать его по сети.
    
    # Для начала давай попробуем просто перехватить вывод в консоль (как ты просил).
    # Это займет несколько минут.
    cmd = "cat /proc/kallsyms\n"
    ser.write(cmd.encode('utf-8'))

    print(f"[*] Читаю вывод и пишу в {OUTPUT_FILE}. Нажми Ctrl+C, чтобы остановить...")
    
    start_time = time.time()
    bytes_received = 0

    with open(OUTPUT_FILE, 'wb') as f:
        try:
            while True:
                # Читаем всё, что есть в буфере
                data = ser.read(ser.in_waiting or 1)
                if data:
                    f.write(data)
                    f.flush() # Сбрасываем на диск, чтобы не потерять при падении
                    bytes_received += len(data)
                    
                    # Выводим прогресс раз в секунду
                    if time.time() - start_time > 1:
                        print(f"\r[*] Получено: {bytes_received} байт...", end='')
                        start_time = time.time()
                        
                # Проверяем, не появилось ли приглашение (например, '#' или '$' в конце строки)
                # Это грубая проверка, но она работает, если в конце вывода консоль вернула приглашение.
                # if data.endswith(b'# ') or data.endswith(b'$ '):
                #     print("\n[*] Похоже, вывод закончен (получено приглашение).")
                #     break
                
        except KeyboardInterrupt:
            print("\n[*] Остановлено пользователем.")
        except Exception as e:
            print(f"\n[!] Ошибка: {e}")
        finally:
            ser.close()
            print(f"\n[*] Готово. Сохранено {bytes_received} байт в {OUTPUT_FILE}")

if __name__ == '__main__':
    main()
