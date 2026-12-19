#!/bin/sh
su macbook -c 'cd /home/macbook; pgrep -f autorun_k.sh >/dev/null || setsid nohup sh autorun_k.sh > autorun.log 2>&1 < /dev/null &'
