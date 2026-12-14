#!/bin/bash
# Serves Stitchy on the local network so the iPad can open it and Add to Home Screen.
cd "$(dirname "$0")"
IP=$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1)
echo "Mac only: http://localhost:8766   (run with BIND=0.0.0.0 ./serve.sh to let the iPad connect)"
echo "Then Share > Add to Home Screen. Ctrl+C stops the server."
python3 -m http.server 8766 --bind ${BIND:-127.0.0.1}
