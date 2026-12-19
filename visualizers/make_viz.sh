#!/usr/bin/env bash
# Render an audio file into an iPod nano 3G-safe music visualizer video.
# Output: 320x240, 30 fps, H.264 Baseline L3.0 (~1.2 Mbps), AAC-LC 160k, .m4v
# Usage: ./make_viz.sh <style> <input-audio> [output.m4v]
#   styles: neon | fractal | cqt | life | pixel | vhs | hacker | djhacker
# Optional env: TITLE="RADIO NANO" (shown by vhs and hacker)
set -euo pipefail
STYLE="$1"; IN="$2"; OUT="${3:-${IN%.*}-$STYLE.m4v}"
TITLE="${TITLE:-RADIO NANO}"
FONT="${FONT:-$(fc-match -f '%{file}' 'DejaVu Sans Mono:bold' 2>/dev/null || echo /System/Library/Fonts/Menlo.ttc)}"
SCAN="drawgrid=w=iw:h=3:t=1:c=black@0.45"
FRACTAL="${FRACTAL:-0.4}"   # djhacker: fractal brightness 0 (off) .. 1 (full trip)
# easter-egg ticker for djhacker: one line every 8 s
EGGS=("DON'T PANIC" "ANSWER = 42" "END OF LINE." "SHALL WE PLAY A GAME?" "JACK IN // DECK ONLINE" "GREETINGS, PROGRAM" "MORE HUMAN THAN HUMAN" "88 MPH ON THE BPM" "TOWEL - PACKED" "THE GRID IS LISTENING")
TICK=""; for i in "${!EGGS[@]}"; do e="${EGGS[$i]//\'/’}"; TICK+=",drawtext=fontfile='$FONT':text='> $e':x=10:y=h-100:fontsize=12:fontcolor=0x33ff66@0.85:enable='eq(mod(floor(t/8),${#EGGS[@]}),$i)'"; done
case "$STYLE" in
  neon)    # glowing stereo vectorscope with motion trails and slow hue drift
    FC="[0:a]avectorscope=s=320x240:r=30:zoom=1.6:draw=line:scale=sqrt:rc=40:gc=200:bc=255:rf=15:gf=8:bf=4,format=yuv420p,lagfun=decay=0.93,gblur=sigma=1.2,hue=H=0.6*t:s=1.4[v]";;
  fractal) # endless Mandelbrot zoom, beat-tinted by a translucent CQT bar layer
    FC="mandelbrot=s=320x240:rate=30:start_scale=3:end_scale=0.00002:end_pts=600:inner=black:outer=normalized_iteration_count:maxiter=512,format=yuv420p,eq=contrast=1.3:saturation=1.6,hue=H=0.4*t[f];[0:a]showcqt=s=320x240:r=30:bar_g=2:sono_h=0:axis=0:bar_t=0.6,format=yuv420p[c];[f][c]blend=all_mode=addition:all_opacity=0.55[v]";;
  cqt)     # piano-roll spectrum + waterfall, softened for a "glass" look
    FC="[0:a]showcqt=s=640x480:r=30:bar_g=2:sono_g=4:axis=0:count=2,scale=320:240:flags=lanczos,format=yuv420p,gblur=sigma=0.6[v]";;
  life)    # Game of Life colony, re-seeded colors, pulsing with the waveform
    FC="life=s=320x240:rate=30:mold=10:r=30:ratio=0.12:death_color=#2a0a4a:life_color=#00ffd0,format=yuv420p[l];[0:a]showwaves=s=320x240:r=30:mode=cline:colors=#ff3cac|#784ba0,format=yuv420p[w];[l][w]blend=all_mode=lighten[v]";;
  pixel)   # chunky 8-bit spectrum bars on an 80x60 grid, blown up with hard pixel edges
    FC="[0:a]showfreqs=s=80x60:rate=30:mode=bar:ascale=log:fscale=log:win_size=1024:cmode=combined:colors=0xff3cac,format=rgb24,geq=r='r(X,Y)':g='if(gt(r(X,Y),40),255*(1-Y/H)*0.9,0)':b='if(gt(r(X,Y),40),120+135*Y/H,0)',lagfun=decay=0.85,scale=320:240:flags=neighbor,drawgrid=w=4:h=4:t=1:c=black@0.55,format=yuv420p[v]";;
  vhs)     # rewound-tape look: fractal + spectrum, chroma bleed, tape noise, scanlines, tracking glitches, VCR OSD
    FC="mandelbrot=s=160x120:rate=30:start_scale=2.5:end_scale=0.0005:end_pts=900:inner=black:outer=normalized_iteration_count[f];[0:a]showcqt=s=160x120:r=30:bar_g=3:sono_h=0:axis=0[c];[f][c]blend=all_mode=lighten,scale=320:240:flags=neighbor,format=yuv420p,rgbashift=rh=-4:bh=4:rv=1,noise=alls=24:allf=t,eq=saturation=1.5:contrast=1.15,$SCAN,drawbox=y='mod(t*90,280)-40':w=iw:h=14:c=white@0.18:t=fill:enable='lt(mod(t,9),1.2)',drawtext=fontfile='$FONT':text='PLAY ▶':x=16:y=14:fontsize=18:fontcolor=white:shadowx=2:shadowy=2,drawtext=fontfile='$FONT':text='SP %{pts\\:hms}':x=16:y=h-34:fontsize=16:fontcolor=white:shadowx=2:shadowy=2,drawtext=fontfile='$FONT':text='$TITLE':x=w-tw-16:y=14:fontsize=16:fontcolor=0x00ffd0:enable='lt(mod(t,4),2)'[v]";;
  hacker)  # green-phosphor CRT terminal: oscilloscope + pixel spectrum, phosphor trails, typing prompt
    FC="[0:a]asplit[a1][a2];[a1]showwaves=s=160x60:r=30:mode=cline:colors=0x33ff66:split_channels=0[w];[a2]showfreqs=s=160x60:rate=30:mode=bar:ascale=log:fscale=log:cmode=combined:colors=0x22aa44[q];[w][q]vstack,pad=160:120:0:0:black,format=rgb24,colorchannelmixer=rr=0:rg=0:rb=0:gr=0.35:gg=0.9:gb=0.35:br=0:bg=0.25:bb=0.1,lagfun=decay=0.9,scale=320:240:flags=neighbor,format=yuv420p,gblur=sigma=0.7,$SCAN,drawtext=fontfile='$FONT':text='C\\:\\\\> $TITLE.EXE':x=10:y=8:fontsize=15:fontcolor=0x33ff66,drawtext=fontfile='$FONT':text='█':x=10+tw*0+190:y=8:fontsize=15:fontcolor=0x33ff66:enable='lt(mod(t,1),0.5)',drawtext=fontfile='$FONT':text='SIG %{eif\\:mod(n*7919,65536)\\:x\\:4}  T+%{pts\\:hms}':x=10:y=h-24:fontsize=13:fontcolor=0x33ff66@0.8[v]";;
  djhacker) # signature look: pixel fractal trip + neon 8-bit EQ + green terminal HUD + VHS damage
    FC="mandelbrot=s=160x120:rate=30:start_scale=2:end_scale=0.0001:end_pts=1200:inner=black:outer=normalized_iteration_count,format=yuv420p,hue=H=0.5*t:s=1.6,eq=brightness=-0.12:contrast=1.2,lutyuv=y=val*$FRACTAL:u=128+(val-128)*$FRACTAL:v=128+(val-128)*$FRACTAL[f];[0:a]showfreqs=s=160x44:rate=30:mode=bar:ascale=log:fscale=log:cmode=combined:colors=0xff2fd0,format=rgb24,geq=r='r(X,Y)':g='if(gt(r(X,Y),40),255*(1-Y/H),0)':b='if(gt(r(X,Y),40),255,0)',lagfun=decay=0.8,pad=160:120:0:76:black,format=yuv420p[q];[f][q]blend=all_mode=lighten,scale=320:240:flags=neighbor,rgbashift=rh=-3:bh=3,noise=alls=14:allf=t,$SCAN,drawbox=y='mod(t*120,300)-30':w=iw:h=10:c=0x00ffd0@0.25:t=fill:enable='lt(mod(t,7),0.6)',drawtext=fontfile='$FONT':text='> $TITLE // DECK A':x=10:y=8:fontsize=14:fontcolor=0x33ff66:shadowx=1:shadowy=1:enable='gte(mod(t,1),0.5)',drawtext=fontfile='$FONT':text='> $TITLE // DECK A█':x=10:y=8:fontsize=14:fontcolor=0x33ff66:shadowx=1:shadowy=1:enable='lt(mod(t,1),0.5)',drawtext=fontfile='$FONT':text='● LIVE':x=w-tw-10:y=8:fontsize=14:fontcolor=0xff2f5f:enable='lt(mod(t,2),1.4)',drawtext=fontfile='$FONT':text='T+%{pts\\:hms}':x=w-tw-10:y=h-100:fontsize=12:fontcolor=0x33ff66@0.8$TICK[v]";;
  *) echo "unknown style $STYLE"; exit 1;;
esac
ffmpeg -hide_banner -loglevel error -y -i "$IN" -filter_complex "$FC" -map "[v]" -map 0:a \
  -c:v libx264 -profile:v baseline -level 3.0 -pix_fmt yuv420p -r 30 \
  -b:v 1200k -maxrate 1400k -bufsize 1400k -g 60 \
  -c:a aac -b:a 160k -ar 44100 -ac 2 -shortest -movflags +faststart "$OUT"
echo "wrote $OUT"
