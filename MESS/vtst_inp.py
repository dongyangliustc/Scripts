import sys
import re
import os

# 原子序数到元素符号的映射表（常用元素）
PERIODIC_TABLE = {
    1: 'H',  6: 'C', 7: 'N', 8: 'O'
}

def get_atom_symbol(atomic_num):
    return PERIODIC_TABLE.get(int(atomic_num), "X")

def extract_gaussian_data_to_string(filepath):
    """
    从 Gaussian 输出文件提取几何和频率，返回 MESS 格式的字符串。
    """
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
    except FileNotFoundError:
        return f"Error: File '{filepath}' not found."

    output_lines = []


    # -----------------------------
    # 1. 提取几何结构
    # -----------------------------
    std_orient_indices = [i for i, line in enumerate(lines) if "Input orientation" in line] # or Standard orientation
    atoms = []

    if not std_orient_indices:
        output_lines.append("Warning: No 'Standard orientation' found in file.")
    else:
        start_idx = std_orient_indices[-1]
        dash_count = 0
        data_start_idx = 0
        for i in range(start_idx, len(lines)):
            if "----------------" in lines[i]:
                dash_count += 1
                if dash_count == 2:
                    data_start_idx = i + 1
                    break

        for i in range(data_start_idx, len(lines)):
            line = lines[i].strip()
            if "----------------" in line:
                break
            parts = line.split()
            if len(parts) >= 6:
                atomic_num = parts[1]
                x, y, z = parts[3], parts[4], parts[5]
                symbol = get_atom_symbol(atomic_num)
                atoms.append(f"{symbol:<4} {x:>14} {y:>14} {z:>14}")

    output_lines.append(f"Geometry[angstrom]          {len(atoms)}")
    for atom_line in atoms:
        output_lines.append(f"  {atom_line}")
    output_lines.append("      Core    RigidRotor\n SymmetryFactor 			0.5\n  End\n")  # 空行
    output_lines.append("""	    Rotor     Hindered     		! KHP3_OH_frag-5-6.xyz now 5-7
          Group                  	8 9 16 15 6
          Axis                   	5  7
          Symmetry                	1
          Potential[kcal/mol]     	12
          0.000000 1.072414 9.464726 6.453935 4.066889 0.725401 5.546556 0.453062 -1.398091 0.441767 8.621353 6.627128
        End
        Rotor     Hindered     		! KHP3_OH_frag-9-1.xyz now 10-1
          Group                  	2 3 4 
          Axis                   	10  1
          Symmetry                	1
          Potential[kcal/mol]     	12
          0.000000 -0.251631 1.970380 1.253764 0.217118 -0.527735 1.779617 1.118849 0.224648 1.234311 1.977910 -0.163780
        End
        Rotor     Hindered     		! KHP3_OH_frag-9-5.xyz now 10-5
          Group                  	1 2 3 4 11 12 13
          Axis                   	10  5
          Symmetry                	1
          Potential[kcal/mol]     	12
          0.000000 5.922435 8.928205 11.103153 6.322786 3.365333 7.998864 10.588595 11.066130 8.228205 5.322435 -0.282379
		End
		Rotor     Hindered     		! 16-15 no bond 
          Group                  	6
          Axis                   	16 15
          Symmetry                	1
          Potential[kcal/mol]     	12
          0.000000 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0  
		End""")  # 空行
    # -----------------------------
    # 2. 提取振动频率
    # -----------------------------
    frequencies = []
    for line in lines:
        if "Frequencies --" in line:
            raw_freqs = line.replace("Frequencies --", "").split()
            frequencies.extend(raw_freqs)

    output_lines.append(f"Frequencies[1/cm]           {len(frequencies)}")
    col_counter = 0
    freq_line = "  "
    for freq in frequencies:
        freq_line += f"{freq:>10} "
        col_counter += 1
        if col_counter == 3:
            output_lines.append(freq_line)
            freq_line = "  "
            col_counter = 0
    if col_counter > 0:
        output_lines.append(freq_line)
    output_lines.append("""      ZeroEnergy[kcal/mol]          {Energy}
      ElectronicLevels[1/cm]        	1
                0       2
 End""")

    return "\n".join(output_lines)

def process_directory(directory=None):
    """
    处理指定目录下的所有 .out 文件，并打印结果，用分隔符分开。
    如果 directory 为 None，则使用当前目录。
    """
    if directory is None:
        directory = os.getcwd()
    elif not os.path.isdir(directory):
        # 如果传入的是文件，则只处理该文件
        if os.path.isfile(directory):
            process_single_file(directory)
            return
        else:
            print(f"Error: '{directory}' is not a valid directory or file.", file=sys.stderr)
            sys.exit(1)

    # 获取所有 .out 文件
    try:
        files = [f for f in os.listdir(directory) if f.endswith('.out')]
    except OSError as e:
        print(f"Error accessing directory '{directory}': {e}", file=sys.stderr)
        sys.exit(1)

    if not files:
        print(f"No .out files found in '{directory}'.", file=sys.stderr)
        return

    # 自然排序（数字部分按数值排序）
    def natural_sort_key(s):
        return [int(c) if c.isdigit() else c for c in re.split(r'(\d+)', s)]

    files.sort(key=natural_sort_key)

    for fname in files:
        full_path = os.path.join(directory, fname)
        # 每个文件前都打印分隔符和注释
        print(f"!************************************\n    RRHO # ! Extracted from: {fname}")
        content = extract_gaussian_data_to_string(full_path)
        print(content)

def process_single_file(filepath):
    """处理单个文件，输出结果，不加额外分隔符（为了兼容旧用法）"""
    print(f"!*************** # {os.path.basename(filepath)}")
    content = extract_gaussian_data_to_string(filepath)
    print(content)

if __name__ == "__main__":
    if len(sys.argv) == 1:
        # 无参数，处理当前目录下所有 .out 文件
        process_directory()
    elif len(sys.argv) == 2:
        arg = sys.argv[1]
        if os.path.isdir(arg):
            process_directory(arg)
        elif os.path.isfile(arg):
            process_single_file(arg)
        else:
            print(f"Error: '{arg}' is not a valid file or directory.", file=sys.stderr)
            sys.exit(1)
    else:
        print("Usage: python extract_mess.py [directory_or_file]")
        sys.exit(1)