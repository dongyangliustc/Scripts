#!/bin/bash
for inf in *.chk
do
/opt/apps/g16-avx/g16/formchk ${inf}
done