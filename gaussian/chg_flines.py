import os
import fileinput
import textwrap

# 获取当前文件夹路径
folder_path = os.getcwd()

# 获取当前文件夹下所有txt文件的路径
gjf_files = [os.path.join(folder_path, f) for f in os.listdir(folder_path) if f.endswith('.gjf')]

# 遍历每个txt文件
for gjf_file in gjf_files:
    # 打开txt文件
    with open(gjf_file, 'r') as f:
        # 读取txt文件的内容
        lines = f.readlines()
    file_name = os.path.splitext(os.path.basename(gjf_file))[0]


    # 在txt文件的第一行之前插入三行
    new_lines = ['%mem=20GB\n', '%nprocshared=10\n', f'%chk={file_name}.chk\n']
    #lines[0:2] = new_lines
    #lines[3] = '# opt freq cc-pvtz em=gd3 m062x\n'
    lines[3] = '# opt freq 6-311+G(d,p)  WB97XD\n'
    #lines[7] = '1 2\n'
    lines[7] = '0 1\n'
    '''# 修改txt文件的前三行
    lines[0] = '%mem=20GB\n'
    lines[1] = '%nprocshared=10\n'
    lines[2] = '# opt=calcall uWB97XD/6-311+g(d,p).\n'
    lines[3] = '# opt=calcall uWB97XD/6-311+g(d,p).\n'
    '''

    # 将修改后的内容写回到文件中
    with open(gjf_file, 'w') as f:
        f.writelines(lines)


'''def modify_files_in_directory(directory_path, line_num, new_content):
    for filename in os.listdir(directory_path):
        if filename.endswith('.gjf'):
            file_path = os.path.join(directory_path, filename)
            with fileinput.FileInput(file_path, inplace=True) as file:
                for i, line in enumerate(file, 1):
                    if i == line_num:
                        print(new_content)
                    else:
                        print(line, end='')

# Example usage
modify_files_in_directory('/path/to/directory', 3, 'new content')
'''


