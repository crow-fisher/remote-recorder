if pid=$(pgrep -f remote_recorder_runtime.py); then
  echo ""
else
  nohup python3 /home/justin/remote_recorder_runtime.py & 
fi