#!/bin/bash
# UART capture: SML-482 (BCM7230) console probe via picocom
set -u
cd /var/home/vitaliy/sml-482-mainline
BAUD=115200
LOG=uart-capture.log
FIFO=uart.fifo
DUR=${1:-45}

pkill -f 'uart.fifo' 2>/dev/null
sleep 1
rm -f "$FIFO" "$LOG"
mkfifo "$FIFO"

# keep FIFO open for writers, send CR every 2.5s to prompt bootloader/console
(
  exec 3>"$FIFO"
  sleep $((DUR + 10)) >&3 &
  n=$(( DUR / 2 ))
  for ((i=0; i<n; i++)); do printf '\r\n' >&3; sleep 2.5; done
) &
KEEPER=$!

timeout "$DUR" picocom -b "$BAUD" -L "$LOG" /dev/ttyUSB0 < "$FIFO" > /dev/null 2>&1
kill "$KEEPER" 2>/dev/null
wait 2>/dev/null
rm -f "$FIFO"
echo "=== capture done, ${DUR}s ==="
wc -c "$LOG"
