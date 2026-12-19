#!/bin/sh
su macbook -c 'cd /home/macbook; pgrep -f autorun_b2.sh >/dev/null || setsid nohup sh autorun_b2.sh > autorun.log 2>&1 < /dev/null &'
