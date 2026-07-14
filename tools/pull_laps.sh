#!/bin/bash
for ((year=2010; year<=2010; year+=1))
do
    for ((round=1; round<=1; round+=1))
    do
        for ((offset=0; offset<=900; offset+=100))
        do
            filename="laps_${year}_${round}_${offset}.json"
            wget "https://api.jolpi.ca/ergast/f1/${year}/${round}/laps/?limit=100&offset=$offset" -O $filename
        done
    done
done
