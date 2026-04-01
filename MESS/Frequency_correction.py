import re
import sys
import os
from typing import List, Optional, Tuple, Dict


class FrequencyFileModifier:
    """
    频率文件修改器

    专门处理特定格式的频率文件：
    1. 查找 Frequencies[1/cm] 开头的行
    2. 处理该行到 ZeroEnergy[kcal/mol] 之间的所有频率值
    3. 查找 ImaginaryFrequency[1/cm] 行的虚频值
    4. 将频率值乘以给定系数
    """

    def __init__(self, coefficient: float = 1.0):
        """
        初始化修改器

        Args:
            coefficient: 频率要乘以的系数
        """
        self.coefficient = coefficient
        self.frequencies_section_pattern = r'^\s*Frequencies\[1/cm\]'
        self.imaginary_frequency_pattern = r'^\s*ImaginaryFrequency\[1/cm\]'
        self.zero_energy_pattern = r'^\s*ZeroEnergy\[kcal/mol\]'

    def find_frequencies_sections(self, file_path: str) -> List[Tuple[int, int, int]]:
        """
        查找所有频率段落的起始和结束位置

        Args:
            file_path: 文本文件路径

        Returns:
            返回包含(段落编号, 起始行号, 结束行号)的列表
            结束行号是 ZeroEnergy 行的上一行
        """
        sections = []

        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                lines = file.readlines()

            section_start = -1
            section_count = 0

            for i, line in enumerate(lines):
                # 查找频率段落的开始
                if re.match(self.frequencies_section_pattern, line):
                    section_start = i + 1  # 转换为1-based行号
                    section_count += 1

                # 查找频率段落的结束（ZeroEnergy行的上一行）
                elif section_start != -1 and re.match(self.zero_energy_pattern, line):
                    # 结束行是当前行的上一行（如果当前行是ZeroEnergy）
                    section_end = i  # 转换为1-based行号，但当前是i+1
                    sections.append((section_count, section_start + 1, section_end))
                    section_start = -1  # 重置，准备查找下一个段落

        except Exception as e:
            print(f"查找频率段落时出错: {e}")

        return sections

    def find_imaginary_frequencies(self, file_path: str) -> List[Tuple[int, str, float]]:
        """
        查找所有 ImaginaryFrequency[1/cm] 行的虚频值

        Args:
            file_path: 文本文件路径

        Returns:
            返回包含(行号, 原始文本, 频率值)的列表
        """
        imaginary_frequencies = []

        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                for line_num, line in enumerate(file, 1):
                    # 查找 ImaginaryFrequency 行
                    if re.match(self.imaginary_frequency_pattern, line):
                        # 提取虚频值
                        matches = re.finditer(r'[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?', line)

                        for match in matches:
                            frequency_str = match.group()
                            try:
                                # 尝试转换为浮点数
                                frequency_value = float(frequency_str)
                                # 检查是否是虚频值（通常在行中）
                                if line.strip().endswith(frequency_str) or ' ' + frequency_str in line:
                                    imaginary_frequencies.append((line_num, frequency_str, frequency_value))
                            except ValueError:
                                continue

        except Exception as e:
            print(f"查找虚频值时出错: {e}")

        return imaginary_frequencies

    def extract_frequencies_from_section(self, file_path: str, start_line: int, end_line: int) -> List[
        Tuple[int, str, float]]:
        """
        从指定段落中提取所有频率值

        Args:
            file_path: 文本文件路径
            start_line: 段落起始行号 (Frequencies行的下一行)
            end_line: 段落结束行号 (ZeroEnergy行的上一行)

        Returns:
            返回包含(行号, 原始文本, 频率值)的列表
        """
        frequencies = []

        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                lines = file.readlines()

            # 确保行号在有效范围内
            if start_line > len(lines) or end_line > len(lines) or start_line > end_line:
                return frequencies

            # 处理频率段落中的每一行
            for line_num in range(start_line, end_line + 1):
                line = lines[line_num - 1]  # 转换为0-based索引

                # 使用正则表达式查找所有频率值
                # 频率值通常是浮点数，可能有空格分隔
                matches = re.finditer(r'[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?', line)

                for match in matches:
                    frequency_str = match.group()
                    try:
                        frequency_value = float(frequency_str)
                        frequencies.append((line_num, frequency_str, frequency_value))
                    except ValueError:
                        continue

        except Exception as e:
            print(f"提取频率值时出错: {e}")

        return frequencies

    def modify_frequencies(self, frequencies_info: List[Tuple[int, str, float]],
                           imaginary_line_nums: set = None) -> List[Tuple[int, str, str]]:
        """
        修改频率值并返回新值

        Args:
            frequencies_info: 包含(行号, 原始文本, 频率值)的列表
            imaginary_line_nums: 虚频行号的集合（用于判断是否取绝对值）

        Returns:
            返回包含(行号, 原始文本, 新文本)的列表
        """
        modified_frequencies = []

        for line_num, original_text, original_value in frequencies_info:
            new_value = original_value * self.coefficient

            # 虚频取绝对值（确保为正值）
            if imaginary_line_nums and line_num in imaginary_line_nums:
                new_value = abs(new_value)

            # 保持原始格式：如果是整数格式则保持整数，否则保持浮点数
            if '.' in original_text or 'e' in original_text.lower():
                # 原始是浮点数或科学计数法
                new_text = f"{new_value:.4f}".rstrip('0').rstrip('.')
            else:
                # 原始是整数格式
                if new_value.is_integer():
                    new_text = str(int(new_value))
                else:
                    new_text = f"{new_value:.4f}".rstrip('0').rstrip('.')

            modified_frequencies.append((line_num, original_text, new_text))

        return modified_frequencies

    def apply_frequency_modifications(self, file_path: str, modifications: List[Tuple[int, str, str]],
                                      output_path: Optional[str] = None) -> bool:
        """
        应用频率修改到文件

        Args:
            file_path: 原始文件路径
            modifications: 修改列表，包含(行号, 原始文本, 新文本)
            output_path: 输出文件路径，如为None则修改原文件

        Returns:
            成功返回True，失败返回False
        """
        if not modifications:
            print("没有需要修改的频率值")
            return False

        try:
            # 读取原始文件
            with open(file_path, 'r', encoding='utf-8') as file:
                lines = file.readlines()

            # 确定输出路径
            if output_path is None:
                output_path = file_path
                # 备份原文件
                backup_path = file_path + '.bak'
                with open(backup_path, 'w', encoding='utf-8') as backup_file:
                    backup_file.writelines(lines)
                print(f"已创建备份文件: {backup_path}")


            # 按行号分组修改
            modifications_by_line = {}
            for line_num, original_text, new_text in modifications:
                if line_num not in modifications_by_line:
                    modifications_by_line[line_num] = []
                modifications_by_line[line_num].append((original_text, new_text))

            # 应用修改
            modifications_applied = 0
            for line_num, replacements in modifications_by_line.items():
                if line_num <= len(lines):
                    line_content = lines[line_num - 1]

                    # 按从长到短的顺序替换，避免部分替换问题
                    replacements.sort(key=lambda x: len(x[0]), reverse=True)

                    for original_text, new_text in replacements:
                        line_content = line_content.replace(original_text, new_text)
                        modifications_applied += 1

                    lines[line_num - 1] = line_content

            # 写入新文件
            with open(output_path, 'w', encoding='utf-8') as file:
                file.writelines(lines)

            print(f"成功应用 {modifications_applied} 处修改到文件: {output_path}")
            return True

        except Exception as e:
            print(f"应用修改时出错: {e}")
            return False

    def process_file(self, file_path: str, output_path: Optional[str] = None) -> Dict[str, int]:
        """
        处理文件的完整流程

        Args:
            file_path: 要处理的文件路径
            output_path: 输出文件路径

        Returns:
            返回处理统计信息
        """
        print(f"开始处理文件: {file_path}")
        print(f"系数: {self.coefficient}")

        result_stats = {
            "sections_found": 0,
            "frequencies_found": 0,
            "imaginary_frequencies_found": 0,
            "frequencies_modified": 0,
            "success": False
        }

        # 1. 查找所有频率段落
        sections = self.find_frequencies_sections(file_path)
        result_stats["sections_found"] = len(sections)

        # 2. 查找所有虚频值
        imaginary_frequencies = self.find_imaginary_frequencies(file_path)
        result_stats["imaginary_frequencies_found"] = len(imaginary_frequencies)

        if not sections and not imaginary_frequencies:
            print("未找到频率段落和虚频值")
            return result_stats

        if sections:
            print(f"找到 {len(sections)} 个频率段落:")
            for section_num, start_line, end_line in sections:
                print(f"  段落 {section_num}: 行 {start_line}-{end_line}")

        if imaginary_frequencies:
            print(f"找到 {len(imaginary_frequencies)} 个虚频值:")
            for line_num, freq_str, _ in imaginary_frequencies:
                print(f"  行 {line_num}: {freq_str}")

        # 3. 从所有段落中提取频率值
        all_frequencies = []

        # 提取段落中的频率值
        for section_num, start_line, end_line in sections:
            frequencies = self.extract_frequencies_from_section(file_path, start_line, end_line)
            all_frequencies.extend(frequencies)
            if frequencies:
                print(f"  段落 {section_num}: 找到 {len(frequencies)} 个频率值")

        # 添加虚频值
        all_frequencies.extend(imaginary_frequencies)

        result_stats["frequencies_found"] = len(all_frequencies)

        if not all_frequencies:
            print("未找到频率值")
            return result_stats

        print(f"总共找到 {len(all_frequencies)} 个频率值（包含 {len(imaginary_frequencies)} 个虚频值）")

        # 4. 修改频率值
        # 获取虚频行号集合
        imaginary_line_nums = {line_num for line_num, _, _ in imaginary_frequencies}
        modifications = self.modify_frequencies(all_frequencies, imaginary_line_nums)
        result_stats["frequencies_modified"] = len(modifications)

        print("修改内容示例 (前15个):")
        for i, (line_num, original, new) in enumerate(modifications[:15]):
            source = "虚频" if any(line_num == l for l, _, _ in imaginary_frequencies) else "实频"
            print(f"  行 {line_num} [{source}]: {original} -> {new}")
        if len(modifications) > 15:
            print(f"  ... 还有 {len(modifications) - 15} 个修改")

        # 5. 应用修改
        success = self.apply_frequency_modifications(file_path, modifications, output_path)
        result_stats["success"] = success

        return result_stats

    def preview_changes(self, file_path: str, max_preview: int = 20) -> None:
        """
        预览将要进行的修改而不实际修改文件

        Args:
            file_path: 要预览的文件路径
            max_preview: 最大预览数量
        """
        print("=" * 60)
        print("预览修改 (不实际修改文件)")
        print("=" * 60)

        # 1. 查找所有频率段落
        sections = self.find_frequencies_sections(file_path)

        # 2. 查找所有虚频值
        imaginary_frequencies = self.find_imaginary_frequencies(file_path)

        if not sections and not imaginary_frequencies:
            print("未找到频率段落和虚频值")
            return

        print(f"找到 {len(sections)} 个频率段落，{len(imaginary_frequencies)} 个虚频值")
        print(f"系数: {self.coefficient}")
        print("-" * 60)

        # 3. 提取所有频率值
        all_frequencies = []

        # 提取段落中的频率值
        for section_num, start_line, end_line in sections:
            frequencies = self.extract_frequencies_from_section(file_path, start_line, end_line)
            all_frequencies.extend(frequencies)

        # 添加虚频值
        all_frequencies.extend(imaginary_frequencies)

        if not all_frequencies:
            print("未找到频率值")
            return

        print(f"总共找到 {len(all_frequencies)} 个频率值")

        # 4. 预览修改
        # 获取虚频行号集合
        imaginary_line_nums = {line_num for line_num, _, _ in imaginary_frequencies}
        modifications = self.modify_frequencies(all_frequencies, imaginary_line_nums)

        # 按段落分组显示
        modifications_by_type = {"实频": [], "虚频": []}

        # 标记虚频
        imaginary_line_nums = {line_num for line_num, _, _ in imaginary_frequencies}

        for line_num, original, new in modifications:
            if line_num in imaginary_line_nums:
                modifications_by_type["虚频"].append((line_num, original, new))
            else:
                modifications_by_type["实频"].append((line_num, original, new))

        # 显示虚频修改
        if modifications_by_type["虚频"]:
            print("\n虚频修改:")
            for i, (line_num, original, new) in enumerate(modifications_by_type["虚频"][:max_preview]):
                print(f"  行 {line_num}: {original} -> {new}")

            total_imaginary = len(modifications_by_type["虚频"])
            if total_imaginary > max_preview:
                print(f"  ... 还有 {total_imaginary - max_preview} 个虚频修改")

        # 显示实频修改（按段落）
        if modifications_by_type["实频"] and sections:
            modifications_by_section = {}
            for line_num, original, new in modifications_by_type["实频"]:
                # 找到对应的段落
                for section_num, start_line, end_line in sections:
                    if start_line <= line_num <= end_line:
                        if section_num not in modifications_by_section:
                            modifications_by_section[section_num] = []
                        modifications_by_section[section_num].append((line_num, original, new))
                        break

            for section_num in sorted(modifications_by_section.keys()):
                print(f"\n段落 {section_num} 实频修改:")
                for i, (line_num, original, new) in enumerate(modifications_by_section[section_num][:max_preview]):
                    print(f"  行 {line_num}: {original} -> {new}")

                total_in_section = len(modifications_by_section[section_num])
                if total_in_section > max_preview:
                    print(f"  ... 还有 {total_in_section - max_preview} 个修改")

        print("-" * 60)
        print(f"总计将修改 {len(modifications)} 个频率值")
        print(f"  - 实频: {len(modifications_by_type['实频'])} 个")
        print(f"  - 虚频: {len(modifications_by_type['虚频'])} 个")
        print("=" * 60)


def main():
    """
    主函数 - 提供命令行接口
    """
    import argparse

    parser = argparse.ArgumentParser(
        description='处理频率文件：将 Frequencies[1/cm] 到 ZeroEnergy[kcal/mol] 之间的频率值和 ImaginaryFrequency[1/cm] 行的虚频值乘以系数',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 将所有频率乘以1.5，预览但不修改
  python Frequency_correction.py input.txt -c 1.5 --preview

  # 将所有频率乘以0.971，修改原文件并创建备份
  python Frequency_correction.py input.txt -c 0.971

  # 将所有频率乘以2.0，保存到新文件
  python Frequency_correction.py input.txt -c 2.0 -o output.txt

  # 处理多个文件
  python frequency_modifier.py file1.txt file2.txt -c 1.1
        """
    )

    parser.add_argument('files', nargs='+', help='要处理的文件路径')
    parser.add_argument('-c', '--coefficient', type=float, required=True,
                        help='频率要乘以的系数（必需）')
    parser.add_argument('-o', '--output', help='输出文件路径（默认修改原文件并创建备份）')
    parser.add_argument('-p', '--preview', action='store_true',
                        help='预览修改而不实际修改文件')

    args = parser.parse_args()

    # 检查文件是否存在
    for file_path in args.files:
        if not os.path.exists(file_path):
            print(f"错误: 文件 {file_path} 不存在")
            sys.exit(1)

    # 创建修改器
    modifier = FrequencyFileModifier(args.coefficient)

    # 处理每个文件
    all_success = True
    for file_path in args.files:
        print("\n" + "=" * 60)

        if args.preview:
            # 预览模式
            modifier.preview_changes(file_path)
        else:
            # 实际处理模式
            if len(args.files) > 1:
                # 多个文件时，为每个文件生成输出文件名
                if args.output:
                    print("警告: 处理多个文件时，-o 参数将被忽略")

                base_name, ext = os.path.splitext(file_path)
                output_file = f"{base_name}_modified{ext}"
                stats = modifier.process_file(file_path, output_file)
            else:
                # 单个文件
                stats = modifier.process_file(file_path, args.output)

            if not stats["success"]:
                all_success = False

            print(f"处理统计: {stats}")

    if all_success:
        print("\n所有文件处理完成")
        sys.exit(0)
    else:
        print("\n部分文件处理失败")
        sys.exit(1)


if __name__ == "__main__":
    main()