#!/bin/sh
# Amendment 6: AqSolDB (external data) and a graph neural network.
cd "$(dirname "$0")/.." || exit 1
for d in results_aq results_newmodels_aq results_gnn_aq results_gnn_orig results_gnn_conf results_gnn_ki; do mkdir -p $d/logs; done
python3 -W ignore -m scripts.run_stage --proc processed_aq --results results_aq --external aqsoldb > results_aq/logs/stage.log 2>&1
python3 -W ignore -m scripts.run_stage --proc processed_aq --results results_newmodels_aq --models svr,et --pairs svr-et --only-m20 > results_newmodels_aq/logs/stage.log 2>&1
python3 -W ignore -m scripts.run_stage --proc processed_aq --results results_gnn_aq --models gnn --pairs gnn-gnn --only-m20 --seeds 0,1 > results_gnn_aq/logs/stage.log 2>&1
python3 -W ignore -m scripts.run_stage --proc processed_ki --results results_gnn_ki --models gnn --pairs gnn-gnn --only-m20 --seeds 0,1 > results_gnn_ki/logs/stage.log 2>&1
python3 -W ignore -m scripts.run_stage --proc processed_confirm --results results_gnn_conf --models gnn --pairs gnn-gnn --only-m20 --seeds 0,1 > results_gnn_conf/logs/stage.log 2>&1
python3 -W ignore -m scripts.run_stage --proc processed --results results_gnn_orig --models gnn --pairs gnn-gnn --only-m20 --seeds 0,1 > results_gnn_orig/logs/stage.log 2>&1
echo ALLDONE > results_aq/logs/alldone.txt
