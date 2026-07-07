#!/bin/bash

echo "=== Parser started at $(date '+%Y-%m-%d %H:%M:%S') ==="

echo "-- Run FreelanceHunt parser --"
timeout 30 python3 ./app/parse_freelancehunt.py 
echo "-- Run Weblancer parser --"
timeout 30 python3 ./app/parse_weblancer.py 
echo "-- Run Proz.com parser --"
timeout 30 python3 ./app/parse_prozcom.py -q
echo "-- Run Fl.ru parser --"
timeout 30 python3 ./app/parse_flru.py -q

