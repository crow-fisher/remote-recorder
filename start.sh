if pid=$(pgrep python3); then
  echo ""
else
  nohup python3 ~/remote_recorder_runtime.py & 
fi