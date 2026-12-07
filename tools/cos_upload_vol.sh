#!/bin/bash
# 用法 tools/cos_upload_vol.sh <书id> <册>：补页面范围旁车 → 国内书影出图并传 COS → 出口核
set -e
D=$(cd "$(dirname "$0")" && pwd); bid=$1; v=$2; cd /tmp
# 令牌：COS 走 /etc/guji_secrets.sh 导出的 ~/.guji_secrets.env（SH_COS_*）；写 R2 用正式 GUJI_DATA_TOKEN
. $HOME/.guji_secrets.env
W="国内书影：补页面范围旁车并传 COS srcbw（用户 Sheldon 12-07 授权各组传 COS）"
if ! GUJI_DATA_TOKEN=$GUJI_DATA_TOKEN_READ guji source pagemeta-check $bid $v >/dev/null 2>&1; then
  GUJI_DATA_TOKEN=$GUJI_DATA_TOKEN_READ python $D/cos_sizes.py $bid $v /tmp/${bid}_$v.sizes.json
  guji source pagemeta $bid $v --src-sizes /tmp/${bid}_$v.sizes.json --why "$W" --by "WYG-B G2"
fi
guji source cos-tier $bid $v --upload --why "$W" --by "WYG-B G2" 2>&1 | tail -3
guji source cos-check $bid $v --iou 3 2>&1 | tail -3
