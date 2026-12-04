#!/bin/bash
# 用法: run_book.sh <key> <id> <书名繁> <拼音> <标题> <Commons册号,逗号> <试跑册号,逗号>
set -e
key=$1; id=$2; name=$3; py=$4; title=$5; files=$6; trial=$7
W=/home/user/work; WS=/home/user/ws/$id
. /home/user/venv/bin/activate
export PYTHONPATH=/home/user/open-guji/guji-manager GUJI_DATA_TOKEN=$GUJI_DATA_TOKEN_READ GUJI_AUTO_BACKFILL=0 GUJI_AUTO_ONLINE_LISTS=0
export GUJI_PRODUCTS_DIR=/home/user/ws/prod_$key
mkdir -p $WS $GUJI_PRODUCTS_DIR
python $W/tools/setup_ws.py $id $name $py "$title" $W/plans/$key.vp.json $W/splits $W $WS $files
(cd /home/user/open-guji-cv && python scripts/shiji_dzg_layout.py --dz $WS/corpus/daizhige --pins $WS/corpus/page_pins.jsonl --books "" | tail -1)
python $W/tools/local_pages.py $W/djvu $W/splits $W/plans/$key.vp.json $WS/data_full $trial
cd $WS
guji db init -w . | tail -2
guji start corpus init -w . | tail -2
for v in ${trial//,/ }; do
  vv=$(printf %02d $v)
  guji pipeline guji_default $vv -w . --pages dev_set --to cell_shrink --no-pack --no-prep > $W/out/run_${key}_$vv.log 2>&1 || echo "run $vv failed"
  dev=$(python - <<P
import yaml;print(','.join(map(str,yaml.safe_load(open('/root/.guji-data/main/$id/books/$vv.yaml'))['dev_set'])))
P
)
  guji seg check $vv -w . --pages $dev --no-defect --out $W/segchk_${key}_$vv > $W/out/seg_${key}_$vv.md 2>&1 || true
done
echo done $key
