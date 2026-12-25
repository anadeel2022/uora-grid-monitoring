set -e
export OPENBLAS_NUM_THREADS=1
sha256sum -c LOCK.sha256 >verified.log
python analyze.py >analysis.log
python audit.py >audit.log &
pid=$!
python review.py >review.log
python accounting.py >accounting.log
python overhead.py >overhead.log
python sensitivity.py >sensitivity.log
python figures.py
wait $pid
