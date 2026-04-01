for i in $(ls -F | grep /)
do
  cd ${i}
  for input in *.out
  do
	 grep 'Free Energies' ${input} > ../Energies
  done
cd ..
done
