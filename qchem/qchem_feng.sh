
source /opt/apps/qchem6/qchem6_flex/qcenv.sh

export QCAUX=/opt/apps/qchem6/qchem6_flex/qcaux

# qchem -np 4 C2H_1011_dyson.in > C2H_1011_dyson.out #单次计算

for i in $(ls -F | grep /)
do
  cd ${i}
  for input in *.in
  do
     output=`echo ${input} | sed "s/in/out/g"`
     qchem -np 4 ${input} > ${output}
  done
cd ..
done

