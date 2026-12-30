#!/bin/bash
# Serves Stitchy from this Mac. ./serve.sh = this Mac only; BIND=0.0.0.0 ./serve.sh = the iPad on the same Wi-Fi can open it too.
cd "$(dirname "$0")"
BIND=${BIND:-127.0.0.1}
echo "On this Mac: http://localhost:8766"
if [ "$BIND" = "127.0.0.1" ]; then
  echo "To let the iPad connect, stop this and run: BIND=0.0.0.0 ./serve.sh"
else
  IP=$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null)
  echo "On the iPad: http://${IP:-this-Macs-IP-address}:8766   then Share > Add to Home Screen"
fi
echo "Ctrl+C stops the server."
python3 -m http.server 8766 --bind "$BIND"
