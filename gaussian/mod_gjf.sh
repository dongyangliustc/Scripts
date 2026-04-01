#!/bin/bash

# 配置参数
LINES_TO_REPLACE=2  # 默认替换前2行，根据实际情况调整

echo "========================================"
echo "GJF文件批量替换脚本"
echo "将替换每个文件的前 $LINES_TO_REPLACE 行"
echo "========================================"

# 处理每个.gjf文件
for file in *.gjf; do
    if [ -f "$file" ]; then
        echo "处理文件: $file"
        
        # 获取文件名（不带扩展名）
        base_name="${file%.gjf}"
        
        # 构建要替换的新内容
        # 注意：这里使用实际的变量值，而不是{file}字符串
        REPLACEMENT_TEXT="%nprocshared=40
%mem=60GB
%oldchk=${base_name}.chk
%chk=${base_name}-b3.chk
# ub3lyp/aug-cc-pvqz guess=mix nosymm int=nobasistransform "
        
        # 创建临时文件
        TEMP_FILE="${file}.tmp.$$"
        
        # 删除前N行，然后在开头插入新内容
        # 使用tail命令删除前N行
        tail -n +$(($LINES_TO_REPLACE + 1)) "$file" > "$TEMP_FILE"
        
        # 在新内容后添加原文件的剩余部分
        {
            echo "$REPLACEMENT_TEXT"
            cat "$TEMP_FILE"
        } > "$file"
        
        # 清理临时文件
        rm -f "$TEMP_FILE"
        
        echo "  新内容已应用到: $file"
        echo "  oldchk: ${base_name}.chk"
        echo "  chk: ${base_name}-b3.chk"
    fi
done

echo "========================================"
echo "处理完成！"
echo "========================================"