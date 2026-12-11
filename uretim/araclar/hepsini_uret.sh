#!/bin/sh
# Betty + kule + 5 rol modunu sırayla üretir ve Saved Games'e kurar. Kesilirse yeniden çalıştırın:
# önbellekte hazır olan metinler atlanır.
cd "$(dirname "$0")/.." || exit 1
PY="${DCS_TR_PYTHON:-python}"  # RVC ortamının python.exe yolu: DCS_TR_PYTHON ortam değişkeniyle verin
uret() { PYTHONIOENCODING=utf-8 "$PY" -u araclar/toplu_uret.py "$@" --kur 2>&1 | grep --line-buffered -v "INFO\|Warning\|warn\|Loading weights"; }
uret --mod TurkceSesModu            --gorunen-ad "Türkçe Ses Modu (F-16C Betty)"     --csv ../satirlar/f16c_vms.csv --telsiz-yok --hizlandirma-yok
uret --mod TurkceSesModu_ATC        --gorunen-ad "Türkçe Ses Modu (Kule)"          --csv ../satirlar/atc_ceviri.csv
uret --mod TurkceSesModu_Wingman    --gorunen-ad "Türkçe Ses Modu (Kanat adamı)"   --csv ../satirlar/roller/TurkceSesModu_Wingman.csv
uret --mod TurkceSesModu_AWACS      --gorunen-ad "Türkçe Ses Modu (AWACS)"         --csv ../satirlar/roller/TurkceSesModu_AWACS.csv
uret --mod TurkceSesModu_Tanker     --gorunen-ad "Türkçe Ses Modu (Tanker)"        --csv ../satirlar/roller/TurkceSesModu_Tanker.csv
uret --mod TurkceSesModu_JTAC       --gorunen-ad "Türkçe Ses Modu (JTAC)"          --csv ../satirlar/roller/TurkceSesModu_JTAC.csv
uret --mod TurkceSesModu_GroundCrew --gorunen-ad "Türkçe Ses Modu (Yer ekibi)"     --csv ../satirlar/roller/TurkceSesModu_GroundCrew.csv
echo "HEPSI BITTI"
