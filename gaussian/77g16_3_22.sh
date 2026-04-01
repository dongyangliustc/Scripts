#!/bin/bash
#SBATCH -p CPU-96C3TB
#SBATCH -N 1
#SBATCH -n 20
#SBATCH --qos=qos_cpu_96c3tb
#SBATCH	--mem 500G

module load gaussian/16/g16.c02

work_dir=`pwd`
echo --------------$work_dir-------------
echo 


icc=0
nfile=`ls ./*.gjf|wc -l`
for inf in *.gjf
do
((icc++))
echo Running ${inf} ... \($icc of $nfile\)
time g16 ${inf}        #输出时间
echo ${inf} has finished
wait
formchk *.chk
#rm *.sh
#rm *.out
echo
done
