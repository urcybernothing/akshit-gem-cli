#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

trap 'echo "[ERROR] ROOTXAKSHIT install failed at line $LINENO. Check network/package output above." >&2' ERR

pkg update -y
pkg install -y python git

if [[ -d "$HOME/akshit-gem-cli/.git" ]]; then
  echo "[INFO] Existing ROOTXAKSHIT checkout found; updating it."
  git -C "$HOME/akshit-gem-cli" pull --ff-only
else
  git clone https://github.com/urcybernothing/akshit-gem-cli.git "$HOME/akshit-gem-cli"
fi

cd "$HOME/akshit-gem-cli"
python -m pip install --upgrade .
echo
echo "[SUCCESS] ROOTXAKSHIT CLI installed."
echo "Run: agx setup && agx doctor"
