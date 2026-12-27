#!/bin/sh
exec socat -T60 TCP-LISTEN:1337,reuseaddr,fork EXEC:/app/ret2win,stderr
