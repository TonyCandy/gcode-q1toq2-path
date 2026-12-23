import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
import glob
import sys

# 导入原文件的转换函数，不修改原文件
from batch_convert_cnc import convert_cnc_modal


class CNCConverterGUI:
    def __init__(self, root):
        self.root = root
        self.root.geometry("600x500")
        self.root.resizable(False, False)
        
        self.selected_path = tk.StringVar()
        self.is_converting = False
        
        self._setup_ui()
    
    def _setup_ui(self):
        # 主框架
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 路径选择区域
        path_frame = ttk.LabelFrame(main_frame, text="选择文件所在路径", padding="10")
        path_frame.pack(fill=tk.X, pady=(0, 10))
        
        path_entry = ttk.Entry(path_frame, textvariable=self.selected_path, font=("Microsoft YaHei", 10))
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        browse_btn = ttk.Button(path_frame, text="浏览...", command=self._browse_folder, width=10)
        browse_btn.pack(side=tk.RIGHT)
        
        # 按钮区域
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.convert_btn = ttk.Button(btn_frame, text="开始转换", command=self._start_conversion)
        self.convert_btn.pack(side=tk.LEFT, padx=5)
        
        # 日志显示区域
        log_frame = ttk.LabelFrame(main_frame, text="转换日志", padding="10")
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = tk.Text(log_frame, height=15, font=("Consolas", 9), state=tk.DISABLED)
        log_scroll = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=log_scroll.set)
        
        log_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 状态标签
        self.status_label = ttk.Label(main_frame, text="就绪", foreground="gray")
        self.status_label.pack(anchor=tk.W, pady=(5, 0))
    
    def _browse_folder(self):
        folder = filedialog.askdirectory(title="选择包含NC/CNC文件的文件夹")
        if folder:
            self.selected_path.set(folder)
    
    def _log(self, message):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.root.update_idletasks()
    
    def _start_conversion(self):
        if self.is_converting:
            return
        
        input_dir = self.selected_path.get().strip().strip('"')
        
        if not input_dir:
            messagebox.showwarning("提示", "请先选择文件所在路径！")
            return
        
        if not os.path.exists(input_dir):
            messagebox.showerror("错误", "文件夹不存在，请检查路径。")
            return
        
        if not os.path.isdir(input_dir):
            messagebox.showerror("错误", "输入的不是文件夹路径。")
            return
        
        # 在新线程中执行转换
        self.is_converting = True
        self.convert_btn.config(state=tk.DISABLED)
        self.status_label.config(text="转换中...", foreground="blue")
        
        # 清空日志
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)
        
        thread = threading.Thread(target=self._do_conversion, args=(input_dir,), daemon=True)
        thread.start()
    
    def _do_conversion(self, input_dir):
        try:
            cnc_files = glob.glob(os.path.join(input_dir, "*.cnc")) + glob.glob(os.path.join(input_dir, "*.nc"))
            
            # 检查是否已有转换过的文件
            converted_files = [f for f in cnc_files if "_南机子_模态版" in os.path.basename(f)]
            if converted_files:
                self._log("❌ 错误：文件夹中已有转换过的文件（包含 _南机子_模态版），请清理后再转换。")
                self._log("   已存在的文件：")
                for f in converted_files:
                    self._log(f"   - {os.path.basename(f)}")
                self._on_conversion_done()
                return
            
            if not cnc_files:
                self._log("❌ 错误：在指定文件夹中未找到 .cnc 或 .nc 文件。")
                self._on_conversion_done()
                return
            
            self._log(f"找到 {len(cnc_files)} 个文件待转换：")
            for f in cnc_files:
                self._log(f"   - {os.path.basename(f)}")
            self._log("-" * 50)
            
            success_count = 0
            fail_count = 0
            
            for file_path in cnc_files:
                file_dir, file_name = os.path.split(file_path)
                name, ext = os.path.splitext(file_name)
                output_path = os.path.join(file_dir, f"{name}_南机子_模态版{ext}")
                
                try:
                    self._log(f"正在转换: {file_name}")
                    # 调用原文件的转换函数
                    convert_cnc_modal(file_path, output_path)
                    success_count += 1
                    self._log(f"✅ 成功: {file_name}")
                except UnicodeDecodeError:
                    self._log(f"❌ 错误：{file_name} 编码不是 UTF-8。跳过此文件。")
                    fail_count += 1
                except Exception as e:
                    self._log(f"❌ 错误：{file_name} 转换失败：{e}")
                    fail_count += 1
            
            self._log("=" * 50)
            self._log(f"✅ 批量转换完成！")
            self._log(f"   成功: {success_count} 个文件")
            self._log(f"   失败: {fail_count} 个文件")
            self._log("=" * 50)
            
            self.root.after(0, lambda: messagebox.showinfo("完成", f"转换完成！\n成功: {success_count} 个文件\n失败: {fail_count} 个文件"))
            
        except Exception as e:
            self._log(f"❌ 发生错误：{e}")
            self.root.after(0, lambda: messagebox.showerror("错误", f"转换过程中发生错误：{e}"))
        
        self._on_conversion_done()
    
    def _on_conversion_done(self):
        self.is_converting = False
        self.convert_btn.config(state=tk.NORMAL)
        self.status_label.config(text="转换完成", foreground="green")


def main():
    root = tk.Tk()
    root.title("北机子bath转南机子")
    
    # 设置程序图标（支持PyInstaller打包后运行）
    if getattr(sys, 'frozen', False):
        icon_path = os.path.join(sys._MEIPASS, "app.ico")
    else:
        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.ico")
    
    if os.path.exists(icon_path):
        root.iconbitmap(icon_path)
    
    app = CNCConverterGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
