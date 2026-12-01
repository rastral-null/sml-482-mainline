# initramfs spec for usr/gen_init_cpio
dir /dev                                   0755 0 0
nod  /dev/console                          0600 0 0 c 5 1
nod  /dev/null                             0666 0 0 c 1 3
dir /proc                                  0755 0 0
dir /sys                                   0755 0 0
dir /tmp                                   0755 0 0
dir /etc                                   0755 0 0
dir /bin                                   0755 0 0
dir /sbin                                  0755 0 0
dir /usr                                   0755 0 0
dir /usr/bin                               0755 0 0
dir /usr/sbin                              0755 0 0
file /init        /var/home/vitaliy/sml-482-mainline/initramfs/init 0755 0 0
file /bin/busybox /var/home/vitaliy/sml-482-mainline/busybox-1.36.1/busybox 0755 0 0
slink /bin/sh     busybox                         0755 0 0
slink /sbin/init  /bin/busybox                    0755 0 0
