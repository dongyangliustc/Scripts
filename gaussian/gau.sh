for i in $(ls -F | grep /)
do
  cd ${i}
  for input in *.gjf
  do
    # 提取文件名（不带扩展名）
    base_name=$(basename "$input" .gjf)
    
    # 定义输出文件名
    output="${base_name}.out"
    
    # 运行 Gaussian 16 并生成输出文件
    g16 < "$input" > "$output"
    
    # 处理与 input 文件名相同的 .chk 文件
    chk_file="${base_name}.chk"
    if [ -f "$chk_file" ]; then
        /opt/apps/g16-avx/g16/formchk "$chk_file"
    fi
    
    # 将文件名和相关能量信息写入 Energies.txt
    echo "$input" >> ../Energies.txt
    grep 'Zero-point correction' "$output" >> ../Energies.txt
    grep 'SCF Done' "$output" | tail -1 >> ../Energies.txt
  done
cd ..
done
