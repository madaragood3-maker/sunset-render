@echo off
npx remotion render src/index.ts Final out/wadi.mp4 --props=projects/wadi/final.json --gl=angle --crf=16 --concurrency=2 --timeout=180000
pause
