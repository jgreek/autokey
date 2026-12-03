#!/bin/bash
# Restart VLC with this month's playlist.
# Usage: open_monthly_playlist.sh [PLAYLISTS_DIR]   (config passes {playlists_dir})

playlists_dir="${1:-$HOME/Archives/playlists}"

pkill VLC
sleep 1
open -a VLC "${playlists_dir}/vplaylist_$(date +%m).m3u"
