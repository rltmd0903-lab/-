set -e
W=/tmp/claude-0/-home-user--/660b7770-ac40-517c-8faa-2285644f0a82/scratchpad/work
O=$W/out
cd $W
python3 ga_sheet.py
python3 plan_sheet.py
node shoot.js $O/GA_sheet.html $O/GA 1587 1123 2.5 1
node shoot.js $O/PLAN_sheet.html $O/PLAN 1587 1123 2.5 1
python3 aerial_sheet.py
node shoot.js $O/AERIAL1.html $O/AERIAL1 1500 938 2
node shoot.js $O/AERIAL2.html $O/AERIAL2 1500 938 2
python3 brochure.py
node shoot.js $O/BROCHURE.html $O/BROCHURE 1600 900 1.2 all
echo sheets-done
