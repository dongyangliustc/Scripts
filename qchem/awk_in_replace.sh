

# 遍历当前文件夹及其子目录中的所有inp 文件
find . -type f -name "*.inp" | while read -r file; do
    # 使用 sed 命令替换字符串
    sed -i 's/_2+.fchk/.fchk/g' "$file" #搜寻字符串替换

#选择特定行数替换
#awk '
#/\$rem/ { 
#    print;  # 输出$rem行
#    flag=1;  # 设置标志，表示进入修改模式
 #   next;   # 跳过当前行，进入下一行
#} 
f#lag && /\$end/ { 
   # print "GUI 2    !Generate .fch file"; 
    #print "BASIS  =  aug-cc-pVTZ"; 
    #print "PRINT_GENERAL_BASIS = TRUE"; 
    #print "METHOD = CCSD(T)"; 
    #print $0;  # 输出$end行
    #flag=0;   # 重置标志，停止修改
    #next;   # 跳过$end行后的内容 存在两个end，因此要注意
#} 
#flag { 
  #  next;  # 在修改模式下，跳过当前行
#} 
#{ 
  #  print;  # 输出其他未被标志控制的行
#}' "$file" > temp && mv temp "$file"

  # 重命名文件
  mv "$file" "$(echo $file | sed 's/_2\+//g')"

done

