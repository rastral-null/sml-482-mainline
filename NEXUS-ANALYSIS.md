# Разбор `nexus.ko` / Nexus API — SML-482 HD Base

Источник: стоковая прошивка `482_PHP/rootfs.bin` (SquashFS) →
`/usr/lib/modules/nexus.ko` (8.2 MB, ELF32 MIPS `REL`, not stripped).

Версия ядра вендора: `3.3.8-3.3 SMP mod_unload modversions BMIPS 32BIT`
License: **Proprietary**.

`nexus.ko` — это не один драйвер, а **пакет ~30 подсистем Broadcom в одном модуле**.

## Масштаб

| Метрика | Значение |
| :-- | --: |
| Размер `.text` | ~3.7 MB |
| Всего символов | 24165 |
| Экспортируемых (глобальных T/D/R/B) | **9309** |
| Импортов из ядра (undefined) | 72 |

## Импорты из ядра (72 символа) — что реально требует от ядра

Этот список — ключ: модуль почти всё делает сам и опирается лишь на самый
базовый слой ядра (память, IRQ, таймеры, kthreads, ioremap). Нет импортов
видео-подсистемы, ALSA, V4L2, DVB, USB, MTD, netdev, sdhci и т.п.

```
add_wait_queue           __copy_user              __register_chrdev
arch_local_irq_restore    cpu_data                 remap_pfn_range
arch_local_irq_save       create_proc_entry        remove_proc_entry
bmem_region_info          default_wake_function    remove_wait_queue
brcm_get_cache_info       disable_irq_nosync       request_threaded_irq
brcm_magnum_spinlock      _dma_cache_wback_inv     schedule
call_usermodehelper_exec  do_gettimeofday          schedule_timeout
call_usermodehelper_setfns down_trylock            simple_strtol
call_usermodehelper_setup down                     snprintf
free_irq                  enable_irq               strlen
freezing_slow_path        _page_cachable_default   strnicmp
__init_waitqueue_head     panic                    strpbrk
__ioremap                 plat_ioremap             strspn
__iounmap                 plat_iounmap             system_freezing_cnt
jiffies                   __kmalloc                __tasklet_hi_schedule
jiffies_to_msecs          kfree                    __udelay
kthread_create_on_node    kthread_should_stop      __unregister_chrdev
kthread_stop              memcmp                   up
memcpy                    memmove                   vprintk
memset                    __mips_test_and_set_bit  vsnprintf
msecs_to_jiffies          _raw_spin_lock_bh        __wake_up
param_ops_string          _raw_spin_lock_irqsave   wake_up_process
__refrigerator            _raw_spin_unlock_bh      _raw_spin_unlock_irqrestore
recalc_sigpending         proc_mkdir
```

Вендорные расширения ядра (`brcm_get_cache_info`, `bmem_region_info`,
`plat_ioremap`, `plat_iounmap`, `brcm_magnum_spinlock`) — часть работы по
мейнлайнингу (см. `MY_*` ниже).

## Главный ABI: NEXUS_* (3599 символов)

`NEXUS_<Module>_<Fn>` — это внутренний объектный API «Nexus» (компоненты,
создаваемые через `NEXUS_..._Create`, управляемые `_Set/_Get/_GetStatus/
_Configure/<модуль>_<метод>`). Это и есть «Nexus API», которым пользуются
`libnexus.so` и приложения (GUI/DirectFB-системы `libdirectfb_bcmnexus_*`).

Модули NEXUS_* (верхние):

```
VideoDecoder 212   Frontend 182     Platform 129     HdmiOutput 100
VideoWindow  98    Display 94       AudioDecoder 70  VideoInput 69
StcChannel 58      SimpleVideoDecoder 56              I2c 55
Playpump 54        Graphics2D 54    Message 52       Recpump 48
PictureCtrl 47     SurfaceClient 43 PidChannel 40    Security 37
SimpleAudioDecoder 42                SimpleAudioPlayback 36
IrBlaster 36       Pwm 34           AudioInput 34    Timebase 33
StillDecoder 32    Smartcard 32     VideoImageInput 31
AudioPlayback 31   AudioOutput 31   PacketSub 30     Module 30
IrInput 30         DmaJob 29        AudioMuxOutput 29 Tuner 28
Remux 28           PictureDecoder 28 AudioCapture 28 AudioMixer 27
Surface 26         RfAudioEncoder 26 EchoCanceller 26  AudioEncoder 26
DolbyVolume 24     VideoDecoderPrimer 22/23           TruVolume 23
SyncChannel 23     InputCapture 23  ...
```

## Бэкенд-модули (низкоуровневые движки Broadcom)

| Префикс | Кол-во | Что это | Аннотация по мейнлайнингу |
| :-- | --: | :-- | :-- |
| `BVDC` | 758 | Video Decoder Core (MPEG2/H.264/VC1...) | отдельная V4L2 (`v4l2_m2m`) или статическая lib; ядроненативный decode уже есть у Broadcom (`bcm-video-dec`)? |
| `BAPE`  | 581 | Audio Processing Engine (DSP-путь) | **DPI/аудио DSP** — проприетарный firmware-BLOB; мейнлайн: ALSA + существующий `brcm` аудио-драйвер или вторичный |
| `BXVD` | 344 | Video decoder driver (регистры HW) | слой регистров → драйвер `bcm723x-video-dec` |
| `BXPT` | 340 | MPEG Program/PID Transport | PID-фильтры → `dmxdev`/`drivers/media/dvb-frontends` |
| `BDSP` | 327 | DSP-обёртка (доступ к DSP в mix) | ядро-часть DSP-сервисов |
| `BXDM` | 308 | Display Manager / (DMA путь) | KB/KMS `drm`/`fbdev` |
| `BVBI` | 244 | Video Backend Interface (вкл. SDI 656) | видео-вход/выход |
| `BHDM` | 134 | HDMI Manager (hotplug, AV rate change) | `drm` HDMI + HPD |
| `BSCD` | 97  | Smartcard Channel | `drivers/misc`; для шифрования CA |
| `BGRC`  | 72  | Graphics Core (2D) | DRM `bcm723x` + виртуальный accel |
| `BSID`  | 67  | **Security ID / уникальный идентификатор** | `security` / OTP driver |
| `BRDC`  | 65  | Broadcast (DVR/time-shift) | DVR-буферы |
| `BI2C`  | 59  | I2C-контроллер | `i2c-bcm` (`i2c-bcm2835`/`i2c-bcm-iproc`?) |
| `BMRC`  | 52  | Memory Resource (фейк/Checker) |   |
| `BASTMlib` | 49 | Audio Setup / Transport Module |   |
| `BBCP`  | 48  | Broadcast Audio Capture (?) |   |
| `bmp4`  | 43  | MP4-парсер | юзерспейс |
| `BKNI`  | 43  | Kernel Nexus Interface (мост Nexus↔ядро) | **эта прослойка уходит при мейнлайнинге** |
| `BHSM`  | 43  | **Локальный узел Key/CA (шифрование)** | `security`/`drivers/misc`; CA |
| `BPVRlib` | 40 | PVR/TimeShift lib | DVR |
| `bavi`  | 36  | Audio/Video In (?) |   |
| `BKIR`  | 31  | IR-контроллер | `drivers/media/rc` (`rc-core`) |
| `BINT`  | 31  | Interrupt | `irqchip` |
| `BSYSlib` | 30 | System lib |   |
| `BSPI`  | 27  | SPI-контроллер | `spi-bcm` |
| `BAVC`  | 27  | Audio/Video Capture |   |
| `BPWM`  | 24  | PWM | `pwm-bcm` |
| `BREG`  | 42  | Register access (регистры) |   |
| `BSYNClib` | 198 | Synchronization (AV sync, PCR) | A/V sync middleware |
| `bmedia` | 98 | Media utilities (ADRTS и т.п.) |   |

## Стратегия «переписывания в открытые блоки»

1. **`BKNI` и `NEXUS_Platform`-импорт → убираем.** Это мост к кастомному ядру
   (`plat_ioremap`, `bmem_region_info`, cache-info). Все прямые обращения к
   железу идут через `plat_ioremap`. Если переписать их на маппинг DT-регионов,
   большая часть `BXxx`-уровня сможет существовать без кастомного ядра.
2. **Аудио (BAPE) — самый проприетарный блок.** DSP-путь бандлирован
   микрокодом. Даже если удалить NEXUS, без этого начнём с простого
   (PCM через I2S/ALSA), а «эффекты» (DolbyVolume, TruVolume) — позже.
3. **Декодеры (BVDC/BXVD) → V4L2 m2m.** Совместимо с `drivers/media/platform/
   bcm`? Проверить, можно ли использовать узел HW декодера из ваниллы.
4. **HDMI (BHDM) → DRM/KMS** (bridge, например `drm-imx-hdmi`-стиль).
5. **IR (BKIR) → rc-core**.
6. **I2C/SPI/PWM/GPIO → стандартные подсистемы ядра**.
7. **Секьюрити (BSID/BHSM) → `drivers/misc` / `security`** минимально.

## Что уже пригодится из DT

- `BDSP` / `BDSP_AllocateRdbRegisters` — прямое подтверждение блока RDB
  (регистры RDB по 0x10406980 — можно сверить с `bcm7231.dtsi`-регионами).
- `BPVRlib`/`BRDC` — long-term фильтр DVR.

## Текущее состояние ванильного ядра

См. `boot-mainline.log`:

- Загрузка: **CFE → `boot -z -elf /vmlinux`** (уже работает).
- CPU: BMIPS4380 SMP (2 ядра) — OK.
- **UART**: `ns16550a0 MMIO32:0x10406980` = `uart2` (важно для консоли).
- Проблемы на старте: `sdhci` ошибка `invalid rl` (`-22`, probe wid = сломать
  конфиг клоков), корневая ФС не находит → panic (`unknown-block(0,0)`).
- Обнаружены: `bcmgenet` (`unimac-mdio`), USB (`ehci-platform`/`ohci`), `jffs2`, NAND.

## Ближайшие задачи

- [ ] Вендор-резерв памяти: DT `memory` / reserved-регионы — избежать паники.
- [ ] Консоль: зафиксировать `uart2 @ 0x10406980`, скорость — проверить.
- [ ] `nexus.ko` → дисассемблировать **только границы подсистем** (заголовки
      экспортов/каталогов), не строчно.
- [ ] Занести классификацию в README для сообщества.

> Ключевая мысль: мейнлайн — это не «переписать 8 МБ кода», а **заменить
> ~30 подсистем их открытыми эквивалентами в ядре** и сохранить только
> утилитарные/аппаратные регистровые слои.
