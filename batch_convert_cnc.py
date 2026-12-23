import re
import os
import glob

def convert_cnc_modal(input_path, output_path):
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

            if 'G53' in original_line or 'M30' in original_line or line_stripped == '%':
                f_out.write(original_line + '\n')
                continue

            if re.match(r'^G0X0\.0000Y0\.0000$', line_stripped) or \
               re.match(r'^G0X0\.0000Y3000\.0000$', line_stripped):
                f_out.write(original_line + '\n')
                continue

            x_match = re.search(r'X([-+]?\d+\.?\d*)', original_line)
            y_match = re.search(r'Y([-+]?\d+\.?\d*)', original_line)

            current_x = float(x_match.group(1)) if x_match else modal_x
            current_y = float(y_match.group(1)) if y_match else modal_y

            if x_match or y_match:
                try:
                    xn = round(-(current_y - 0), 4)
                    yn = round(current_x, 4)

                    if abs(xn) < 1e-6:
                        xn = 0.0
                    if abs(yn) < 1e-6:
                        yn = 0.0

                    new_line = original_line
                    
                    if x_match and not y_match:
                        new_line = re.sub(r'X[-+]?\d+\.?\d*', f"Y{yn:.4f}", new_line)
                    
                    elif y_match and not x_match:
                        new_line = re.sub(r'Y[-+]?\d+\.?\d*', f"X{xn:.4f}", new_line)
                    
                    else:
                        new_line = re.sub(r'X[-+]?\d+\.?\d*', f"X{xn:.4f}", new_line)
                        new_line = re.sub(r'Y[-+]?\d+\.?\d*', f"Y{yn:.4f}", new_line)

                    f_out.write(new_line + '\n')
                    convert_count += 1

                    if x_match:
                        modal_x = float(x_match.group(1))
                    if y_match:
                        modal_y = float(y_match.group(1))

                except ValueError:
                    print(f"⚠️  警告：无法解析坐标行，已跳过：{original_line.strip()}")
                    f_out.write(original_line + '\n')
            
            else:
                f_out.write(original_line + '\n')

    print(f"\n✅ 模态续效专版转换成功！100%模拟雕刻机取坐标逻辑")
    print(f"   共处理 {line_count} 行，转换坐标 {convert_count} 处")
    print(f"   输出文件：{output_path}")
    print("\n⚠️  重要提示：转换后请先空跑验证刀路，确认无异常后再加工")

def batch_convert():
    print("="*60)
    print("   CNC 北机子 → 南机子 批量转换程序 v1.0")
    print("   ✅ 批量处理 .cnc 和 .nc 文件")
    print("   ✅ 使用模态续效转换逻辑")
    print("="*60)

    input_dir = input("\n请拖入包含NC/CNC文件的文件夹路径: ").strip().strip('"')

    if not os.path.exists(input_dir):
        print("❌ 错误：文件夹不存在，请检查路径。")
        return

    if not os.path.isdir(input_dir):
        print("❌ 错误：输入的不是文件夹路径。")
        return

    cnc_files = glob.glob(os.path.join(input_dir, "*.cnc")) + glob.glob(os.path.join(input_dir, "*.nc"))

    if not cnc_files:
        print("❌ 错误：在指定文件夹中未找到 .cnc 或 .nc 文件。")
        return

    print(f"\n找到 {len(cnc_files)} 个文件待转换：")
    for f in cnc_files:
        print(f"   - {os.path.basename(f)}")

    confirm = input("\n是否开始转换？(y/n): ").strip().lower()
    if confirm != 'y':
        print("已取消转换。")
        return

    success_count = 0
    fail_count = 0

    print("\n" + "-"*60)
    print("开始批量转换...")
    print("-"*60 + "\n")

    for file_path in cnc_files:
        file_dir, file_name = os.path.split(file_path)
        name, ext = os.path.splitext(file_name)
        output_path = os.path.join(file_dir, f"{name}_南机子_模态版{ext}")

        try:
            print(f"正在转换: {file_name}")
            convert_cnc_modal(file_path, output_path)
            success_count += 1
        except UnicodeDecodeError:
            print(f"❌ 错误：{file_name} 编码不是 UTF-8。跳过此文件。")
            fail_count += 1
        except Exception as e:
            print(f"❌ 错误：{file_name} 转换失败：{e}")
            fail_count += 1

    print("\n" + "="*60)
    print(f"✅ 批量转换完成！")
    print(f"   成功: {success_count} 个文件")
    print(f"   失败: {fail_count} 个文件")
    print("="*60)

if __name__ == "__main__":
    batch_convert()
