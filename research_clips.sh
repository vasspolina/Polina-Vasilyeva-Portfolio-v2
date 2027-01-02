#!/bin/bash
# Cuts the two Open Studios films into the short pieces on the Research pages.
#   research_clips.sh <ffmpeg> <font film, 2000x878> <artists film, 1920x1080>
FF=$1; A=$2; B=$3; O="$(cd "$(dirname "$0")" && pwd)/assets/research"; mkdir -p "$O"
cut() { # name, film, start, end, filter
  local n=$1 f=$2 s=$3 e=$4 v=$5
  "$FF" -v error -y -nostdin -ss "$s" -to "$e" -i "$f" -an -vf "$v,format=yuv420p" -c:v libx264 -preset slow -crf "${CRF:-25}" -movflags +faststart "$O/$n.mp4"
  "$FF" -v error -y -nostdin -i "$O/$n.mp4" -frames:v 1 -c:v libwebp -quality 82 "$O/$n.webp"
}
both="crop=1988:736:4:74,scale=1400:-2"
L() { echo "crop=588:736:$((4+$1)):74"; }      # Polina's half, 4 to 5
R() { echo "crop=588:736:$((1008+$1)):74"; }   # Ouliana's half, 4 to 5
wide="scale=1440:-2"; T() { echo "crop=864:1080:$1:0,scale=720:-2"; }
j() { cut "$@" & while [ "$(jobs -rp | wc -l)" -ge 3 ]; do sleep .2; done; }
j font-1 "$A" 56 66 "$both"
j font-2 "$A" 16.5 23.5 "$(L 260)"
j font-3 "$A" 16.5 23.5 "$(R 0)"
j font-4 "$A" 120 128 "$(L 130)"
j font-5 "$A" 90 98 "$(R 260)"
j font-6 "$A" 35.5 43.5 "$(L 400)"
j font-7 "$A" 286 298 "$both"
j open-1 "$B" 23.5 30.4 "$wide"
j open-2 "$B" 3.35 6.2 "$(T 560)"
j open-3 "$B" 79.1 87.0 "$wide"
j open-4 "$B" 30.75 38.55 "$(T 640)"
j open-5 "$B" 18.65 23.2 "$wide"
j open-6 "$B" 55.1 62.8 "$(T 580)"
j open-7 "$B" 89.3 91.75 "$(T 720)"
j open-8 "$B" 48.3 50.1 "$wide"
j open-9 "$B" 101.85 104 "$(T 560)"
j open-10 "$B" 92.05 96.85 "$wide"
j open-11 "$B" 110.6 115 "crop=784:980:620:0,scale=720:-2"
CRF=27
i=0; for r in "0 14.5" "16 31" "33.5 53.5" "55.5 86.5" "89.5 107" "113.5 129" "131.5 143" "143 152" "152 164.5" "165 176" "176.5 192" "205 227" "227 239" "243 259.5" "261 290"; do
  set -- $r; i=$((i+1)); j letter-$i "$A" "$1" "$2" "$both"; done
wait
