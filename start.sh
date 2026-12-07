#!/bin/bash
XDG_RUNTIME_DIR=/run/user/1000

if pid=$(pgrep -f remote_recorder_runtime.py); then
  echo ""
else
  python3 /home/justin/remote_recorder_runtime.py & 
fi