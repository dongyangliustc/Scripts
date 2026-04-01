#!/bin/bash

# 设置模板文件路径
template_file="template.gjf"

# 遍历当前目录中的所有 .in 文件
for in_file in *.in; do
    # 生成新的 .gjf 文件名称，与 .in 文件名相同
    gjf_file="${in_file%.in}.gjf"
    
    # 提取第二行到第一个$end之间的分子坐标
     molecule_coordinates=$(awk 'NR>=2 && $0 !~ /^\$end/ {print}' "$in_file")
   # 提取第八行到最后一行之间的分子坐标
     #molecule_coordinates=$(awk 'NR>=8 {print}' "$in_file")

   # 检查分子坐标是否为空
    if [[ -z "$molecule_coordinates" ]]; then
        echo "Error: No molecule coordinates found in $in_file"
        continue
    fi

# 确保分子坐标没有特殊字符影响 sed
escaped_coordinates=$(echo "$molecule_coordinates" | sed ':a;N;$!ba;s/\n/\\n/g')

# 使用 printf 确保处理正确
sed "s|\[molecule\]|$escaped_coordinates|" "$template_file" > "$gjf_file"

#替换in文件中分子坐标的名字
# sed -i "s/molecule_name/$(basename "$in_file" .in)/g" "$gjf_file"

    echo "Generated $gjf_file from $in_file"
done