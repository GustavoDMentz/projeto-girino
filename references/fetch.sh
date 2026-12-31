#!/bin/bash
cd "$(dirname "$0")/pdf"
f(){ [ -s "$1" ] || curl -sSL -m 100 -o "$1" "$2"; echo "$1 $(file -b "$1" | cut -c1-50) $(stat -c%s "$1")"; }
f cumming_dettling_feds2020.pdf https://www.federalreserve.gov/econres/feds/files/2020002pap.pdf &
f cumming_dettling_boe2019.pdf https://www.bankofengland.co.uk/-/media/boe/files/working-paper/2019/monetary-policy-and-birth-rates-the-effect-of-mortgage-rate-pass-through-on-fertility.pdf &
f dettling_kearney_nber.pdf https://www.nber.org/system/files/working_papers/w17485/w17485.pdf &
f brazil_lottery_nber.pdf https://conference.nber.org/conf_papers/f209752.pdf &
f daysal_iza13417.pdf https://repec.iza.org/dp13417.pdf &
f ora_oxford.pdf https://ora.ox.ac.uk/objects/uuid:2c4054e4-bcbd-40e4-b3ac-9a96d7e2597c/files/r4t64gq49w &
wait
