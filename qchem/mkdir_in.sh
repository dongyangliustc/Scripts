#!/bin/bash

# 遍历当前目录中的所有 .in 文件
for input_file in *.in; do
    # 提取文件名（不含扩展名）
    base_name=$(basename "$input_file" .in)
    
    # 创建与文件名相符的目录
    mkdir -p "$base_name"  # 创建目录，-p 选项会忽略已存在的目录
    
    # 将文件移动到新创建的目录中
    mv "$input_file" "$base_name/"

    # 提示文件已被移动
    echo "$input_file has been moved to $base_name/"
done

