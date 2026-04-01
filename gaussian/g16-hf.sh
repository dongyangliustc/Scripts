#!/bin/bash
#SBATCH -N 1 #节点数
#SBATCH -n 40 #核数
#SBATCH	--mem 60G #申请内存数
#SBATCH -p hfacnormal01 #申请队列，还有还有一个hfacnormal02队列可使用
#SBATCH -t 25-0 #作业时长上限

export PATH=$PATH:/public/share/hjbustc/app/g16
export GAUSS_EXEDIR=/public/share/hjbustc/app/g16


#/public/share/hjbustc/app/g16/g16 24KHP_1_nirc-h2o.gjf
#formchk 24KHP_1_nirc-h2o.chk




批量计算当前路径所有gjf文件
icc=0
nfile=`ls ./*.gjf|wc -l`
for inf in *.gjf
do
((icc++))
echo Running ${inf} ... \($icc of $nfile\)
time /public/home/hjbustc/app/g16/g16 < ${inf} > ${inf//gjf/out}
echo ${inf} has finished
echo
done
