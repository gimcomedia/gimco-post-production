#!/usr/bin/env bash
# html-frame-kit · audio_mix.sh — ستيمات + ميكس ريل بفويس أوفر.
# الاستخدام: audio_mix.sh VO.wav MUSIC.wav MUSIC_START_SEC DUR OPEN_AT_SEC OUTDIR [FOLEY.wav]
# - المزيكا واطية (0.09) لحد OPEN_AT (لحظة الانقلاب/الكشف)، وبتفتح لـ 0.17 في 0.7 ثانية، وDucking سايدتشين تحت الفويس.
# - الماستر: loudnorm −14.3 ثم ليميتر بأوفرسامبل (×4) → حوالي −14 LUFS وبيك ≤ −1 dBTP. الرقم مش بديل عن السمع.
set -e
VO=$1; M=$2; MS=$3; D=$4; OPEN=$5; OUT=$6; FOLEY=${7:-}
mkdir -p "$OUT"
ffmpeg -v error -y -i "$VO" -af "apad=whole_dur=$D,aresample=48000" -ac 2 -c:a pcm_s24le "$OUT/VO.wav"
ffmpeg -v error -y -ss "$MS" -t "$D" -i "$M" -i "$OUT/VO.wav" -filter_complex "[0:a]aresample=48000,volume='if(lt(t,$OPEN),0.09,if(lt(t,$OPEN+0.7),0.09+0.08*(t-$OPEN)/0.7,0.17))':eval=frame,afade=t=in:d=0.6,afade=t=out:st=$(python3 -c "print($D-1.2)"):d=1.2[m0];[1:a]asplit[sc][x];[x]anullsink;[m0][sc]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=450[m]" -map "[m]" -t "$D" -c:a pcm_s24le "$OUT/Music.wav"
if [ -n "$FOLEY" ]; then IN="-i $OUT/VO.wav -i $FOLEY -i $OUT/Music.wav"; N=3; else IN="-i $OUT/VO.wav -i $OUT/Music.wav"; N=2; fi
ffmpeg -v error -y $IN -filter_complex "amix=inputs=$N:normalize=0,loudnorm=I=-14.3:TP=-2.5:LRA=11,aresample=192000,alimiter=limit=0.84:attack=2:release=50,aresample=48000[a]" -map "[a]" -t "$D" -c:a pcm_s24le "$OUT/Mix.wav"
ffmpeg -hide_banner -i "$OUT/Mix.wav" -af ebur128=peak=true -f null - 2>&1 | grep -E " I:|Peak:" | tail -2
