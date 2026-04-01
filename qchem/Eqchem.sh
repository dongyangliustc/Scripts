for i in $(ls -F | grep /)
do
  cd ${i}
  for input in *.in
  do
     output=`echo ${input} | sed "s/in/out/g"`
	 echo "${output}" >> ../Energies.txt
	 grep ' CCSD(T) total energy' ${output} >> ../Energies.txt

  done
cd ..
done
