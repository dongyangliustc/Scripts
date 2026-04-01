#!/bin/bash
#SBATCH -p CPU-192C768GB
#SBATCH -N 1
#SBATCH -n 40
#SBATCH --qos=qos_cpu_192c768gb
#SBATCH	--mem 60G

module load gaussian/16/g16.c02

config="rotor_config.txt"   # 配置文件路径

# 按行读取配置文件
while IFS= read -r inf; do
    # 读取文件名后，再读取下一行作为键列表
    if ! IFS= read -r bond_line; then
        echo "错误：配置文件格式不正确（缺少键列表行）"
        break
    fi

    echo "处理文件: $inf"
    echo "旋转键列表: $bond_line"

    # 检查文件是否存在
    if [[ ! -f "$inf" ]]; then
        echo "警告：文件 $inf 不存在，跳过"
        continue
    fi

    # 使用 Multiwfn 转换 .fchk 为 .xyz
    /home/feng2011group/lidongyang2023/software/Multiwfn_3.8_dev_bin_Linux_noGUI/Multiwfn ${inf} << EOF > /dev/null
100
2
2
mol.xyz
0
q
EOF

    # 对当前文件，遍历其指定的所有旋转键
    for bond in $bond_line; do
        echo "  当前键: $bond"

        # 修改 gentor.ini 第一行
        sed -i "1s|.*|$bond|" gentor.ini

        # 运行 gentor（自动回车）
        echo | ./gentor

        # 运行 molclus
        ./molclus

        # 保存结果，文件名包含原文件名和键信息
        cp isomers.xyz "${inf%.*}-${bond}_out.xyz"
        echo "    结果保存为: ${inf%.*}-${bond}_out.xyz"
    done

    echo "完成文件: $inf"
    echo "----------------------------------------"
done < "$config"