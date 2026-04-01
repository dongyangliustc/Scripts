#!/bin/bash
#SBATCH -p 2TB-AEP-Mem
#SBATCH -N 1
#SBATCH -n 40
#SBATCH --qos=aepmemqos
#SBATCH --time=10-00
#SBATCH	--mem 360G

module list
echo y | module clear
module list

module load orca/5.0.3/openmpi/4.1.1

work_dir=`pwd`
echo $work_dir

icc=0
for i in `ls -F |grep /`
do
cd ./$i
echo -------$i---------
for inf in *.inp
do
((icc++))
if [ -f *.mkl ]
then 
  orca_2mkl ${inf%.*} -gbw
  echo Running ${inf} ... \ $icc 
fi
echo Running ${inf} ... \ $icc 
/opt/orca/5.0.3/openmpi/4.1.1/orca ${inf%.*}.inp > ${inf%.*}.out      
echo ${inf} has finished
echo
done
cd $work_dir
done