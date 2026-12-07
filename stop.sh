#!/bin/bash
XDG_RUNTIME_DIR=/run/user/1000

if pid=$(pgrep -f remote_recorder_runtime.py); then
  pkill -f remote_recorder_runtime.py
else
  echo ""
fi