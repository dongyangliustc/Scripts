import re
from typing import List, Dict


def parse_file(filename: str) -> List[Dict]:
    """
    解析KHP.txt文件，提取每个结构的坐标和频率数据
    """
    with open(filename, 'r') as f:
        content = f.read()

    structures = []
    current_structure = None
    parsing_coords = True

    for line in content.strip().split('\n'):
        line = line.strip()
        if not line:
            continue

        # 检查是否是新结构的开始
        if line.startswith('output_file:'):
            if current_structure:
                structures.append(current_structure)

            name_parts = line.split(':', 1)
            if len(name_parts) > 1:
                structure_name = name_parts[1].strip()
            else:
                structure_name = line

            current_structure = {
                'name': structure_name,
                'coords': [],
                'freqs': []
            }
            parsing_coords = True
        elif line.startswith('------'):
            parsing_coords = False
        elif parsing_coords:
            # 解析坐标行
            parts = line.split()
            if len(parts) >= 4:  # 原子符号 + 三个坐标
                current_structure['coords'].append(line)
        else:
            # 解析频率行
            parts = line.split()
            for freq in parts:
                try:
                    f_val = float(freq)
                    current_structure['freqs'].append(f_val)
                except ValueError:
                    continue

    if current_structure:
        structures.append(current_structure)

    return structures


def format_frequencies_simple(freqs: List[float]) -> str:
    """
    简化版频率格式化：每行3个频率
    """
    if not freqs:
        return ""

    lines = []
    for i in range(0, len(freqs), 3):
        line_freqs = []
        for j in range(3):
            if i + j < len(freqs):
                # 保留原始值，不进行格式化转换
                line_freqs.append(str(freqs[i + j]))
        if line_freqs:
            lines.append(' '.join(line_freqs))

    return '\n'.join(lines)


def create_structure_output(struct_data: Dict, index: int) -> str:
    """
    创建简化版结构输出 Barrier	B-W{index}   R  W{index} #VTST
    """
    template = f""" 
 ! Data from: {struct_data['name']} !
 Variational
   RRHO            !             {index}
 Geometry[angstrom]           {len(struct_data['coords'])}
{chr(10).join(struct_data['coords'])}
      Core    RigidRotor
        SymmetryFactor 			0.5  
      End
      Frequencies[1/cm]                {len(struct_data['freqs'])}
{format_frequencies_simple(struct_data['freqs'])}
      ZeroEnergy[kcal/mol]          [energy]
      ElectronicLevels[1/cm]        	1
                0       2
 End"""

    return template


def create_simple_output_file(structures: List[Dict], output_filename: str = "output_simple.vtst") -> None:
    """
    创建简化版输出文件
    """
    with open(output_filename, 'w') as f:
        for i, struct in enumerate(structures):
            structure_output = create_structure_output(struct, i + 1)
            f.write("!************************************\n")
            f.write(structure_output)
            f.write("\n\n")


def main():
    # 解析输入文件
    input_file = "KHP.txt"
    structures = parse_file(input_file)

    print(f"从 {input_file} 中解析出 {len(structures)} 个结构")

    # 显示每个结构的信息
    for i, struct in enumerate(structures):
        print(f"\n结构 {i + 1}: {struct['name']}")
        print(f"  原子数: {len(struct['coords'])}")
        print(f"  频率数: {len(struct['freqs'])}")

        # 显示前几个原子坐标
        if struct['coords']:
            print(f"  前3个原子坐标:")
            for j in range(min(3, len(struct['coords']))):
                print(f"    {struct['coords'][j]}")

        # 显示前几个频率
        if struct['freqs']:
            print(f"  前6个频率: {struct['freqs'][:6]}")

    # 创建输出文件
    output_file = "converted_simple.vtst"
    create_simple_output_file(structures, output_file)

    print(f"\n转换完成！输出文件: {output_file}")
    #print("\n注意：")
    #print("1. 能量行使用了占位符 [energy]")
    #print("2. 原子数量根据实际数据自动设置")
    #print("3. 频率数量根据实际数据自动设置")
    #print("4. 每行输出3个频率")
    #print("5. 这是一个基础版本，需要后续手动调整")


if __name__ == "__main__":
    main()