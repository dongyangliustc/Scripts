#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import re
import sys

au2kcal = 627.5095
def extract_relative_energies(directory, output_file):
    """
    处理指定目录下所有 .xyz 文件，提取包含 "Geom" 的行中的 G 值，
    以每个文件的第一个 G 值为零点，计算后续值的相对变化，
    并按以下格式输出到 output_file：
        filename.xyz
        val1 val2 val3 ...
    每个文件占两行。
    """
    # 正则表达式：匹配 G = 数值（支持科学计数法）
    g_pattern = re.compile(r'G\s*=\s*([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)')

    # 获取所有 .xyz 文件（不区分大小写）
    xyz_files = [f for f in os.listdir(directory) if f.lower().endswith('.xyz')]
    if not xyz_files:
        print(f"警告：目录 '{directory}' 中没有找到 .xyz 文件。")
        return

    # 按文件名排序，使输出有序（可选）
    xyz_files.sort()

    # 打开输出文件（写入模式）
    with open(output_file, 'a') as out_f:
        for filename in xyz_files:
            filepath = os.path.join(directory, filename)
            print(f"正在处理: {filepath}")

            g_values = []
            # 读取文件
            with open(filepath, 'r') as f:
                for line in f:
                    if 'geom' in line.lower():  # 检查是否包含 Geom
                        match = g_pattern.search(line)
                        if match:
                            g_values.append(float(match.group(1)))

            # 如果没有找到任何 G 值，跳过该文件
            if not g_values:
                print(f"  注意：文件 {filename} 中没有找到包含 'Geom' 且含 G 值的行，跳过。")
                continue

            # 计算相对值（以第一个为基准）
            first = g_values[0]
            relative = [(val - first) * au2kcal for val in g_values]

            # 写入输出：文件名 + 相对值列表（空格分隔）
            out_f.write(f"{filename}\n")
            out_f.write(" ".join(f"{v:.6f}" for v in relative) + "\n")

    print(f"处理完成！结果已保存到 {output_file}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("用法: python rotor_grep_xyz.py <目录路径> <输出文件>")
        sys.exit(1)

    target_dir = sys.argv[1]
    out_file = sys.argv[2]

    if not os.path.isdir(target_dir):
        print(f"错误：目录 '{target_dir}' 不存在。")
        sys.exit(1)

    extract_relative_energies(target_dir, out_file)