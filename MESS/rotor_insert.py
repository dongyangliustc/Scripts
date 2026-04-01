#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
import sys


def parse_result(result_file):
    """
    解析result.txt文件，返回一个字典，键为基名（如'isoprene'），值为该基名对应的
    (文件名, 数值行字符串) 列表，保持原文件顺序。
    文件名格式预期为：基名-数字1-数字2.xyz
    """
    result_dict = {}
    with open(result_file, 'r', encoding='utf-8') as f:
        lines = [line.rstrip('\n') for line in f]

    i = 0
    while i < len(lines):
        filename = lines[i].strip()
        if not filename:
            i += 1
            continue
        # 确保下一行存在
        if i + 1 >= len(lines):
            print(f"警告：文件 {filename} 缺少数值行，跳过")
            i += 1
            continue
        values_line = lines[i + 1].rstrip()
        # 提取基名（假设格式：基名-数字-数字.xyz）
        # 使用正则：基名部分可以是任意字符，但需以-数字-数字.xyz结尾
        m = re.match(r'^(.*?)-\d+-\d+\.xyz$', filename)
        if not m:
            print(f"警告：文件名 {filename} 不符合预期格式，跳过")
            i += 2
            continue
        base = m.group(1)
        if base not in result_dict:
            result_dict[base] = []
        result_dict[base].append((filename, values_line))
        i += 2
    return result_dict


def generate_rotor_block(filename, values_line, indent='        '):
    """
    根据文件名和数值行生成完整的转子定义块（多行字符串）。
    indent: 每行前导缩进（默认8个空格）
    """
    # 从文件名提取两个数字
    # 文件名格式：基名-数字1-数字2.xyz
    m = re.match(r'^.*-(\d+)-(\d+)\.xyz$', filename)
    if not m:
        raise ValueError(f"无法从文件名 {filename} 提取数字")
    num1, num2 = m.group(1), m.group(2)

    # 计算数值个数（按空格分割）
    num_values = len(values_line.split())

    # 构建块
    lines = []
    lines.append(f"{indent}Rotor     Hindered     		! {filename}")
    lines.append(f"{indent}  Group                  	[Group] ")
    lines.append(f"{indent}  Axis                   	{num1}  {num2}")
    lines.append(f"{indent}  Symmetry                	1")
    lines.append(f"{indent}  Potential[kcal/mol]     	{num_values}")
    lines.append(f"{indent}  {values_line}")
    lines.append(f"{indent}End")
    return '\n'.join(lines)


def insert_blocks(template_file, result_dict, output_file):
    """
    读取模板文件，在每一个well或Barrier行后的第一个End行之后插入对应的转子块。
    将修改后的内容写入output_file。
    """
    trigger_keywords = ['Well', 'Barrier', 'Bimolecular']  #'Fragment'

    with open(template_file, 'r', encoding='utf-8') as f:
        lines = [line.rstrip('\n') for line in f]

    new_lines = []
    i = 0
    while i < len(lines):
        line = lines[i]
        new_lines.append(line)

        # 检查当前行是否包含trigger_keywords
        # 注意：需要取该行的第二个词作为基名
        stripped = line.strip()
        if stripped:
            # 提取第一个单词（不区分大小写）
            first_word = stripped.split()[0]
            if first_word in trigger_keywords:
                parts = stripped.split()
                if len(parts) >= 2:
                    base = parts[1]  # 第二个词
                    # 找到该行之后第一个以End开头的行（忽略前导空格）
                    j = i + 1
                    end_index = None
                    while j < len(lines):
                        if lines[j].strip().startswith('End'):
                            end_index = j
                            break
                        j += 1
                    if end_index is not None:
                        # 将已经处理到end_index的行先加入new_lines（注意当前行已加，需要加中间行）
                        # 当前行已加入，我们需要将i+1到end_index的所有行加入
                        for k in range(i + 1, end_index + 1):
                            new_lines.append(lines[k])
                        # 现在在end行之后插入所有匹配的转子块
                        if base in result_dict:
                            for filename, val_line in result_dict[base]:
                                block = generate_rotor_block(filename, val_line)
                                new_lines.append(block)  # 添加整个块，注意块内已有缩进
                        # 更新i到end_index，因为我们已经处理了这些行
                        i = end_index
                    else:
                        print(f"警告：在行 {i} 之后未找到End，跳过该well/Barrier")
                else:
                    print(f"警告：well/Barrier行缺少第二个词: {line}")
        i += 1

    # 写入输出文件
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(new_lines))
    print(f"处理完成，结果已保存至 {output_file}")


def main():
    if len(sys.argv) != 4:
        print("用法: python insert_rotors.py <result.txt> <模板文件> <输出文件>")
        sys.exit(1)

    result_file = sys.argv[1]
    template_file = sys.argv[2]
    output_file = sys.argv[3]

    # 解析result.txt
    result_dict = parse_result(result_file)
    print("解析到的基名及对应文件：")
    for base, files in result_dict.items():
        print(f"  {base}: {[f[0] for f in files]}")

    # 插入并生成新文件
    insert_blocks(template_file, result_dict, output_file)


if __name__ == "__main__":
    main()