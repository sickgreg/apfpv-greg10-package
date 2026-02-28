#!/bin/sh

if [ -e /usr/share/openipc/customizer.ran ]; then
    exit 0
else
	cli -s .isp.exposure 10
	cli -s .video0.fps 60
	cli -s .video0.bitrate 12000
	cli -s .video0.codec h265
	cli -s .video0.rcMode cbr
	cli -s .outgoing.enabled true
	cli -s .records.split 5
	cli -s .records.notime true

	chmod +x /etc/init.d/*
	chmod +x /usr/bin/*
	chmod +x /etc/rc.local
	chmod +x /var/www/cgi-bin/*.cgi
	chmod +x /var/www/cgi-bin/p/*.cgi
	chmod +x /usr/share/udhcpc/default.script
	
	fw_setenv wlanssid OpenIPC
	fw_setenv wlanpass 12345678
	fw_setenv wlanchan

    touch /usr/share/openipc/customizer.ran

fi

exit 0
