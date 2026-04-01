#Convert geometry (final, input orientation) in all Gaussian .out files in current folder to .gjf file by Multiwfn
#!/bin/bash
icc=0
nfile=`ls *.out|wc -l`
for inf in *.fchk
do
((icc++))
echo Converting ${inf} to ${inf//fchk/in} ... \($icc of $nfile\)
/home/lidongyang/software/Multiwfn_3.8_dev_bin_Linux_noGUI/Multiwfn_noGUI ${inf} << EOF > /dev/null
100
2
21
${inf//fchk/in}
0
q
EOF
done
