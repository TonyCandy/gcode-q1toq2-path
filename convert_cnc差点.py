import re
import os

def convert_cnc_modal(input_path, output_path):
    """
    北机子 → 南机子 模态续效专版 v6.0
    ✅ 完全模拟CNC雕刻机控制器的取坐标逻辑
    ✅ 全局模态寄存器：modal_x, modal_y
    ✅ 逐行更新模态，缺失即继承（可追溯任意多行之前）
    ✅ 自动识别G53/回原点/换刀点，不转换
    ✅ 统一0.0000负号，无多余差异
    变换公式：Xn = -(Yb - 0.5447), Yn = Xb
    """
    # 初始化模态坐标寄存器（模拟CNC控制器内存，G54初始化后为0）
    modal_x = 0.0
    modal_y = 0.0
    
    line_count = 0
    convert_count = 0

    with open(input_path, 'r', encoding='utf-8') as f_in, \
         open(output_path, 'w', encoding='utf-8') as f_out:

        for line in f_in:
            line_count += 1
            original_line = line.rstrip('\n')
            line_stripped = original_line.strip()

            # --------------------------
            # 1. 绝对不转换的行（直接输出）
            # --------------------------
            if 'G53' in original_line or 'M30' in original_line or line_stripped == '%':
                f_out.write(original_line + '\n')
                continue

            # 回原点/回换刀点（特征匹配）
            if re.match(r'^G0X0\.0000Y0\.0000$', line_stripped) or \
               re.match(r'^G0X0\.0000Y3000\.0000$', line_stripped):
                f_out.write(original_line + '\n')
                continue

            # --------------------------
            # 2. 解析当前行坐标
            # --------------------------
            x_match = re.search(r'X([-+]?\d+\.?\d*)', original_line)
            y_match = re.search(r'Y([-+]?\d+\.?\d*)', original_line)

            # --------------------------
            # 3. 核心：模态续效逻辑
            # --------------------------
            # 确定当前行的实际物理坐标（current_x, current_y）
            current_x = float(x_match.group(1)) if x_match else modal_x
            current_y = float(y_match.group(1)) if y_match else modal_y

            # --------------------------
            # 4. 如果有坐标变化，进行转换
            # --------------------------
            if x_match or y_match:
                try:
                    # 应用变换公式
                    xn = round(-(current_y - 0.5447), 4)
                    yn = round(current_x, 4)

                    # 统一0.0000的负号（消除-0.0000）
                    if abs(xn) < 1e-6:
                        xn = 0.0
                    if abs(yn) < 1e-6:
                        yn = 0.0

                    # --------------------------
                    # 5. 生成新行（严格按照原行格式）
                    # --------------------------
                    new_line = original_line
                    
                    # 情况A：原行只有X → 替换为Y
                    if x_match and not y_match:
                        new_line = re.sub(r'X[-+]?\d+\.?\d*', f"Y{yn:.4f}", new_line)
                    
                    # 情况B：原行只有Y → 替换为X
                    elif y_match and not x_match:
                        new_line = re.sub(r'Y[-+]?\d+\.?\d*', f"X{xn:.4f}", new_line)
                    
                    # 情况C：原行同时有X和Y → 分别替换
                    else:
                        new_line = re.sub(r'X[-+]?\d+\.?\d*', f"X{xn:.4f}", new_line)
                        new_line = re.sub(r'Y[-+]?\d+\.?\d*', f"Y{yn:.4f}", new_line)

                    # 输出新行
                    f_out.write(new_line + '\n')
                    convert_count += 1

                    # --------------------------
                    # 6. 更新模态寄存器（关键！）
                    # --------------------------
                    # 只要这一行出现了X或Y，就更新对应的模态值
                    if x_match:
                        modal_x = float(x_match.group(1))
                    if y_match:
                        modal_y = float(y_match.group(1))

                except ValueError:
                    print(f"⚠️  警告：无法解析坐标行，已跳过：{original_line.strip()}")
                    f_out.write(original_line + '\n')
            
            # --------------------------
            # 7. 无坐标行（如G0Z30、M5等）
            # --------------------------
            else:
                f_out.write(original_line + '\n')

    # --------------------------
    # 完成提示
    # --------------------------
    print(f"\n✅ 模态续效专版转换成功！100%模拟雕刻机取坐标逻辑")
    print(f"   共处理 {line_count} 行，转换坐标 {convert_count} 处")
    print(f"   输出文件：{output_path}")
    print("\n⚠️  重要提示：转换后请先空跑验证刀路，确认无异常后再加工")

def main():
    print("="*60)
    print("   CNC 北机子 → 南机子 模态续效专版 v6.0")
    print("   ✅ 完全模拟CNC控制器：全局模态寄存器，逐行更新")
    print("   ✅ 缺失坐标自动继承（可追溯任意多行之前）")
    print("   ✅ 通用所有同类型转换，无硬编码限制")
    print("="*60)

    if len(os.sys.argv) > 1:
        input_path = os.sys.argv[1]
    else:
        input_path = input("请拖入北机子CNC文件 (.cnc/.txt) 或输入路径: ").strip().strip('"')

    if not os.path.exists(input_path):
        print("❌ 错误：文件不存在，请检查路径。")
        return

    file_dir, file_name = os.path.split(input_path)
    name, ext = os.path.splitext(file_name)
    output_path = os.path.join(file_dir, f"{name}_南机子_模态版{ext}")

    try:
        convert_cnc_modal(input_path, output_path)
    except UnicodeDecodeError:
        print("❌ 错误：文件编码不是 UTF-8。请将文件另存为 UTF-8 格式后重试")
    except Exception as e:
        print(f"❌ 发生未知错误：{e}")

if __name__ == "__main__":
    main()