#!/bin/sh
# Amendment 5 pipeline: Ki datasets (5 models, full grid), then the two new model families on the three dataset groups (m = 20 only).
cd "$(dirname "$0")/.." || exit 1
python3 -W ignore -m scripts.run_stage --proc processed_ki --results results_ki --targets chembl_targets_ki --std-type Ki > results_ki/logs/stage.log 2>&1
python3 -W ignore -m scripts.run_stage --proc processed_ki --results results_newmodels_ki --models svr,et --pairs svr-et --only-m20 > results_newmodels_ki/logs/stage.log 2>&1
python3 -W ignore -m scripts.run_stage --proc processed_confirm --results results_newmodels_conf --models svr,et --pairs svr-et --only-m20 > results_newmodels_conf/logs/stage.log 2>&1
python3 -W ignore -m scripts.run_stage --proc processed --results results_newmodels_orig --models svr,et --pairs svr-et --only-m20 > results_newmodels_orig/logs/stage.log 2>&1
echo ALLDONE > results_ki/logs/alldone.txt
