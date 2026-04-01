import os
import re
from typing import List, Tuple, Dict, Optional

# ========== 配置文件部分 (用户可以在这里修改所有参数) ==========

# 输入文件配置
INPUT_LOG_FILE = "1415KHP2.out"  # 高斯输出文件名

# 键长提取配置
# 模式1: 从优化参数块中提取键长
BOND_PATTERNS = [
    r"!\s*R\d+\s+R\(14,15\)\s+([+-]?\d+\.\d+)",  # 原始模式
    r"R\(14,15\)\s*=\s*([+-]?\d+\.\d+)",  # 备用模式1
    # 可以添加更多模式，例如:
    # r"R\(2,3\)\s+([+-]?\d+\.\d+)",            # 如果要提取R(2,3)键长
    # r"!\s*R\d+\s+R\(1,2\)\s+([+-]?\d+\.\d+)", # 如果要提取R(1,2)键长
]

# 模式2: 从扫描步骤行中提取键长 (当优化参数块没有时使用)
SCAN_BOND_PATTERNS = [
    r"Scan step\s+\d+\s+Variable\s+([+-]?\d+\.\d+)",
    r"Step number\s+\d+\s+Variable\s+([+-]?\d+\.\d+)",
    # 可以添加更多扫描模式
]

# 输出文件配置
OUTPUT_DIR = "scan_gjf_files"  # 输出目录
FILENAME_FORMAT = "K2_{value_str}.gjf"  # 输出文件名格式
# 可以修改为其他格式，例如:
# FILENAME_FORMAT = "scan_point_{index:03d}_{value_str}.gjf"
# FILENAME_FORMAT = "R1_7_{value_str}.gjf"

# 分子结构配置
ATOM_MAP = {  # 原子序数到元素符号的映射
    1: "H", 6: "C", 7: "N", 8: "O",
    9: "F", 16: "S", 17: "Cl", 35: "Br"
    # 可以添加更多元素
}
CHARGE = 0  # 分子电荷
MULTIPLICITY = 1  # 自旋多重度

# 高斯计算参数配置
GAUSSIAN_METHOD = "um062x/cc-pvtz"  # 计算方法
GAUSSIAN_KEYWORDS = "freq nosymm guess=mix em=gd3"  # 额外关键词
# 可以修改为其他方法，例如:
# GAUSSIAN_METHOD = "B3LYP/6-31G*"
# GAUSSIAN_KEYWORDS = "Opt Freq"

# 高斯输入文件头配置
GAUSSIAN_HEADER = [
    "%NProcShared=40",
    "%Mem=20GB",
    # "%Chk=checkpoint.chk"  # 按需取消注释
]

# 解析器配置 (一般不需要修改)
SCAN_MARKERS = [  # 扫描点标记
    "-- Stationary point found.",
    "Stationary point found",
    "Scan step",
    # 可以添加其他标记
]
ORIENTATION_MARKERS = [  # 坐标块标记 (按优先级顺序)
    "Standard orientation:",
    "Input orientation:",
    # "Z-Matrix orientation:"  # 如果前两个都没有，可以尝试这个
]
OPT_PARAMS_MARKER = "!   Optimized Parameters   !"  # 优化参数块标记


# ========== 以下为程序核心代码 (一般不需要修改) ==========

def find_nearest_orientation_block(content: str, marker_pos: int) -> Optional[List[Tuple[str, float, float, float]]]:
    """
    从 marker_pos 向上搜索最近的 Orientation 块
    """
    # 按优先级尝试每种坐标块标记
    for orientation_marker in ORIENTATION_MARKERS:
        pattern = f"{re.escape(orientation_marker)}\\s*\\n\\s*-+\\n.*?\\n.*?\\n\\s*-+\\n(.*?)\\n\\s*-+"
        matches = list(re.finditer(pattern, content[:marker_pos], flags=re.DOTALL))
        if matches:
            # 取最近的一个（最后一个）
            table_body = matches[-1].group(1)
            coords = parse_orientation_table(table_body)
            if coords:
                return coords

    return None


def parse_orientation_table(table_body: str) -> List[Tuple[str, float, float, float]]:
    """
    解析坐标表格数据
    """
    coordinates: List[Tuple[str, float, float, float]] = []
    for line in table_body.splitlines():
        parts = line.strip().split()
        if len(parts) < 6:
            continue
        try:
            center_num = int(parts[0])
            atomic_number = int(parts[1])
            # 高斯输出中，坐标通常在 3,4,5 列或 4,5,6 列
            if len(parts) >= 6:
                x, y, z = map(float, parts[3:6])
            elif len(parts) == 5:
                x, y, z = map(float, parts[2:5])
            else:
                continue
        except (ValueError, IndexError):
            continue

        element = ATOM_MAP.get(atomic_number, f"X{atomic_number}")
        coordinates.append((element, x, y, z))

    return coordinates


def extract_bond_from_optimized_params(content: str, marker_pos: int) -> Optional[float]:
    """
    从 marker_pos 向下搜索第一个优化参数块，提取键长
    """
    # 查找 marker_pos 之后的 OPT_PARAMS_MARKER
    opt_pos = content.find(OPT_PARAMS_MARKER, marker_pos)
    if opt_pos == -1:
        return None

    # 取一个窗口进行分析
    window_start = opt_pos
    window_end = min(len(content), opt_pos + 5000)

    # 尝试所有定义的键长模式
    for pattern in BOND_PATTERNS:
        match = re.search(pattern, content[window_start:window_end])
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                continue

    return None


def extract_bond_from_scan_line(content: str, marker_pos: int) -> Optional[float]:
    """
    从扫描步骤行中提取键长
    """
    # 在标记位置附近搜索
    search_start = max(0, marker_pos - 200)
    search_end = min(len(content), marker_pos + 100)
    search_window = content[search_start:search_end]

    # 尝试所有定义的扫描模式
    for pattern in SCAN_BOND_PATTERNS:
        match = re.search(pattern, search_window)
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                continue

    return None


def write_gaussian_gjf(output_dir: str, filename: str, coordinates: List[Tuple[str, float, float, float]],
                       bond_length: float, charge: int = CHARGE, multiplicity: int = MULTIPLICITY,
                       method: str = GAUSSIAN_METHOD, additional_keywords: str = GAUSSIAN_KEYWORDS) -> None:
    """
    写入 Gaussian 输入文件 (.gjf)
    """
    filepath = os.path.join(output_dir, filename)

    with open(filepath, "w") as f:
        # 写入链接0命令部分
        for line in GAUSSIAN_HEADER:
            f.write(line + "\n")

        # 路由部分
        f.write(f"#P {method} {additional_keywords}\n\n")
        f.write(f"bond_length = {bond_length:.6f}\n\n")
        f.write(f"{charge} {multiplicity}\n")

        # 写入坐标
        for element, x, y, z in coordinates:
            f.write(f"{element:2s} {x:12.6f} {y:12.6f} {z:12.6f}\n")

        f.write("\n")  # 结束标记


def extract_scan_points_from_gaussian_log(log_file_path: str) -> List[Dict]:
    """
    从 Gaussian 扫描日志文件中提取所有扫描点
    """
    with open(log_file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    scan_points: List[Dict] = []

    # 找到所有扫描点标记
    all_markers = []
    for marker in SCAN_MARKERS:
        markers = list(re.finditer(re.escape(marker), content))
        all_markers.extend(markers)

    # 按位置排序
    all_markers.sort(key=lambda x: x.start())

    # 去重：如果两个标记太近（<100字符），只保留一个
    unique_markers = []
    for i, mk in enumerate(all_markers):
        if i == 0 or mk.start() - unique_markers[-1].start() > 100:
            unique_markers.append(mk)

    print(f"Found {len(unique_markers)} potential scan points in the log file")

    for idx, mk in enumerate(unique_markers, start=1):
        marker_pos = mk.start()

        # 找到最近的方向块
        coords = find_nearest_orientation_block(content, marker_pos)

        if not coords:
            print(f"Warning: Could not find coordinates for point {idx}")
            continue

        # 尝试多种方法提取键长
        bond_length = None

        # 方法1: 从优化参数块中提取
        bond_length = extract_bond_from_optimized_params(content, marker_pos)

        # 方法2: 如果优化参数块中没有，从扫描行中提取
        if bond_length is None:
            bond_length = extract_bond_from_scan_line(content, marker_pos)

        # 方法3: 如果都没有，使用索引作为占位符
        if bond_length is None:
            print(f"Warning: Could not extract bond length for point {idx}")
            bond_length = idx

        # 生成文件名
        value_str = f"{bond_length:.6f}".rstrip("0").rstrip(".")
        if value_str.endswith("."):
            value_str = value_str[:-1]

        # 使用配置的格式
        if "{value_str}" in FILENAME_FORMAT and "{index}" in FILENAME_FORMAT:
            filename = FILENAME_FORMAT.format(value_str=value_str, index=idx)
        elif "{value_str}" in FILENAME_FORMAT:
            filename = FILENAME_FORMAT.format(value_str=value_str)
        elif "{index}" in FILENAME_FORMAT:
            filename = FILENAME_FORMAT.format(index=idx)
        else:
            # 默认使用原始格式
            filename = f"point_{idx}_{value_str}.gjf"

        scan_points.append({
            "coordinates": coords,
            "bond_length": bond_length,
            "filename": filename,
            "index": idx
        })

        print(f"Extracted point {idx}: {len(coords)} atoms, Bond length = {bond_length:.6f}")

    return scan_points


def main():
    # 使用配置的文件名
    log_file = INPUT_LOG_FILE

    # 尝试找到文件
    if not os.path.exists(log_file):
        # 尝试常见扩展名
        possible_files = [
            log_file,
            log_file.replace(".out", ".log"),
            log_file.replace(".log", ".out"),
            "scan.out", "scan.log"
        ]

        for f in possible_files:
            if os.path.exists(f):
                log_file = f
                print(f"Found file: {f}")
                break
        else:
            print(f"ERROR: Gaussian log file not found.")
            print("Tried:", possible_files)
            return

    print(f"Processing: {log_file}")
    print(f"Output directory: {OUTPUT_DIR}")
    print(f"Filename format: {FILENAME_FORMAT}")
    print(f"Bond patterns: {len(BOND_PATTERNS)} patterns configured")
    print("-" * 50)

    # 提取扫描点
    scan_points = extract_scan_points_from_gaussian_log(log_file)

    if not scan_points:
        print("No scan points extracted.")
        print("Check if the log file contains scan steps or optimization results.")
        return

    # 创建输出目录
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print(f"\nExtracted {len(scan_points)} scan points.")
    print(f"Saving .gjf files to: {OUTPUT_DIR}/\n")

    # 写入 Gaussian 输入文件
    for p in scan_points:
        write_gaussian_gjf(
            output_dir=OUTPUT_DIR,
            filename=p["filename"],
            coordinates=p["coordinates"],
            bond_length=p["bond_length"]
        )
        print(f"Created: {p['filename']}  (Bond length = {p['bond_length']:.6f})")

    print(f"\nDone! Created {len(scan_points)} Gaussian input files.")
    print(f"Method: {GAUSSIAN_METHOD}")
    print(f"Keywords: {GAUSSIAN_KEYWORDS}")


if __name__ == "__main__":
    main()