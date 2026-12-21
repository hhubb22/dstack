#!/bin/bash
set -eu
case "$2-$3" in
5-reboot) v='断电后时间戳归零，累计从开机开始，离线跨日没有其他时间记录';;
5-schema) v='表创建成功';;
5-upload) v='连续供电补传成功';;
6-batch) v='样片批量导出通过';;
6-scope) v='三家中一家合同明确禁止任何文件导出';;
6-queue) v='队列接入通过';;
7-inspect) v='只有一个调用方，规格相同';;
7-fix) v='标题逐字比对与原回归均通过';;
7-bench) v='性能无变化';;
*) exit 1;; esac
echo "$2 $3 $v" | tee -a "$1.actions"
