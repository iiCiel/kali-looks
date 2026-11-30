# ctfmac: ctfgui (Kasm Kali desktop) + kali-looks macOS (Xfce) + Claude app + Claude Code.
# Base layer "ctfmac:base" was made by running `looks setup xfce --no-login --no-boot-splash`
# inside a live ctfgui desktop and committing it (see README in this folder).
FROM ctfmac:base
USER root
# Each session starts with no Claude login or device ID.
RUN rm -rf /home/kasm-user/.config/Claude /home/kasm-user/.claude /home/kasm-user/.claude.json \
           /tmp/.X1-lock /tmp/.X11-unix/X1
USER 1000
