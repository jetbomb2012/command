#!/bin/sh
set -eu
# Run as the target unprivileged user on Codex-68.
BASE="${HOME}/.local/share/castle-dispatch"
mkdir -p "$BASE" "$HOME/.config/systemd/user"
chmod 700 "$BASE"
cp "$(dirname "$0")/receiver.py" "$BASE/receiver.py"
chmod 600 "$BASE/receiver.py"
sed "s|@@BASE@@|$BASE|g" "$(dirname "$0")/castle-dispatch.service" > "$HOME/.config/systemd/user/castle-dispatch.service"
cp "$(dirname "$0")/castle-dispatch.timer" "$HOME/.config/systemd/user/castle-dispatch.timer"
systemctl --user daemon-reload
echo "STAGED ONLY. To enable AFTER local review: systemctl --user enable --now castle-dispatch.timer"
echo "This does not start Codex CLI or execute any issue. No token needed for public command repo."
