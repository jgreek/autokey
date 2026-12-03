#!/bin/bash

# Kill VLC if running
pkill VLC

# Wait 1 second
sleep 1

# Get current month number (01-12)
month=$(date +%m)

# Construct playlist path
playlist_path="/Users/johngreek/Archives/playlists/vplaylist_${month}.m3u"

# Open the playlist with VLC
open -a VLC "$playlist_path"