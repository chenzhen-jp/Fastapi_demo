import chardet

# 检查文件编码
with open('D:/Boeye_project/templates/Base_pc_info.html', 'rb') as f:
    rawdata = f.read()
    result = chardet.detect(rawdata)
    print(f"文件编码: {result}")

# 读取文件内容
with open('D:/Boeye_project/templates/Base_pc_info.html', 'r', encoding=result['encoding']) as f:
    content = f.read()
    print(f"文件行数: {len(content.splitlines())}")
    
# 检查文件末尾
lines = content.splitlines()
for i, line in enumerate(lines[-10:], len(lines)-9):
    print(f"第{i}行: {repr(line)}")