P=/tmp/claude-0/-home-user--/660b7770-ac40-517c-8faa-2285644f0a82/scratchpad/work/../bvenv/bin/python
cd /tmp/claude-0/-home-user--/660b7770-ac40-517c-8faa-2285644f0a82/scratchpad/work
for sh in C D A B; do nice -n 19 $P video.py -- '{"shot":"'$sh'","samples":10,"out":"/tmp/claude-0/-home-user--/660b7770-ac40-517c-8faa-2285644f0a82/scratchpad/work/frames"}' > log_v$sh.txt 2>&1; done
echo VDONE
