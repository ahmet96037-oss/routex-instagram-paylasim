#!/bin/zsh
# Mac yedek zamanlayıcıyı kurar: GitHub cron gecikirse 13:08, 13:38, 14:15, 15:00, 19:08, 19:40, 20:30'da paylaşımı başlatır.
# Saati gelmemiş ya da zaten paylaşılmış dilimde hiçbir şey yapmaz (durum.json). Kaldırmak: launchctl bootout gui/$(id -u)/com.routex.instagram-yedek
P=~/Library/LaunchAgents/com.routex.instagram-yedek.plist
{ echo '<?xml version="1.0" encoding="UTF-8"?><!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd"><plist version="1.0"><dict><key>Label</key><string>com.routex.instagram-yedek</string><key>ProgramArguments</key><array><string>/bin/zsh</string><string>-c</string><string>/opt/homebrew/bin/gh workflow run paylas.yml -R ahmet96037-oss/routex-instagram-paylasim -f tur=otomatik; echo "$(date) tetiklendi" &gt;&gt; /tmp/routex-yedek.log</string></array><key>StartCalendarInterval</key><array>'
for t in 13:08 13:38 14:15 15:00 19:08 19:40 20:30; do echo "<dict><key>Hour</key><integer>${t%:*}</integer><key>Minute</key><integer>$((10#${t#*:}))</integer></dict>"; done
echo '</array></dict></plist>'; } > $P
plutil -lint $P && { launchctl bootout gui/$(id -u)/com.routex.instagram-yedek 2>/dev/null; launchctl bootstrap gui/$(id -u) $P && echo "Kuruldu."; }
