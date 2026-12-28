#!/bin/sh
# the storm of MAX WIN, packed for the game.  sh tools/storm_pack.sh <wide film> <upright film>     (made without loss by tools/storm_film.py)
enc() { nice -n 5 ffmpeg -y -loglevel error -i "$1" -vf "scale=$2:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slower -profile:v high -crf $3 -tune animation -bf 2 -x264-params "keyint=72:min-keyint=12" -force_key_frames 4.25 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -an -movflags +faststart "$4"; ls -la "$4" | awk '{print $5,$9}'; }
[ -n "$1" ] && { enc "$1" 1600:900 ${HD:-33} public/a/hd/storm.mp4; enc "$1" 928:522 ${SD:-32} public/a/sd/storm.mp4; }
[ -n "$2" ] && enc "$2" 560:1210 ${UP:-32} public/a/sd/storm_p.mp4
