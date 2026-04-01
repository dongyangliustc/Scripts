for i in $(ls -F | grep /)
do
  cd ${i}
  for input in *.gjf
  do
     output=`echo ${input} | sed "s/gjf/out/g"`
     g16 < ${input} > ${output}
     /opt/apps/g16-avx/g16/formchk *.chk
	 echo "${input}" >> ../Energies.txt
	 grep 'Free Energies' ${output} >> ../Energies.txt
  done
cd ..
done
