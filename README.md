# 北机子bath转南机子

CNC 数控程序批量转换工具。用于将 CNC 程序（`.cnc` / `.nc`）按"模态续效"逻辑做坐标转换，生成"南机子模态版"输出文件，供南机子设备加工使用。

## 目录结构

```
北机子bath转南机子/
├── gui_main.py                        # GUI 入口（Tkinter），批量转换界面
├── batch_convert_cnc.py               # 核心转换逻辑（模态坐标转换 + 批量入口）
├── app.ico                            # 程序图标
├── build.bat                          # 一键打包脚本（PyInstaller onefile）
├── 北机子bath转南机子.spec            # PyInstaller 打包配置
└── dist/
    └── 北机子bath转南机子.exe         # 打包后的可执行程序（交付产物）
```

> `build\` 为 PyInstaller 打包中间产物目录，执行 `build.bat` 时自动生成，不入仓库。

## 源码说明

| 文件 | 作用 |
| --- | --- |
| [gui_main.py](gui_main.py) | GUI 主程序：选择文件所在文件夹，批量转换 `.cnc` / `.nc` 文件，实时显示转换日志，转换完成后弹出成功/失败统计 |
| [batch_convert_cnc.py](batch_convert_cnc.py) | 核心转换逻辑：按模态续效逻辑转换坐标（变换公式 `Xn = -(Yb - 0), Yn = Xb`），并含命令行批量转换入口 `batch_convert()` |

打包链路：`北机子bath转南机子.spec` → 入口 `gui_main.py` → `from batch_convert_cnc import convert_cnc_modal`。
因此最终 exe 使用的转换算法就是 `batch_convert_cnc.py`。

## 构建与运行

### 本地运行源码

直接用 Python 运行 `gui_main.py` 即可启动图形界面。

### 打包为可执行程序

在项目目录下执行：

```
build.bat
```

脚本会依次安装 PyInstaller 并执行打包，最终输出位于：

```
dist\北机子bath转南机子.exe
```

打包配置见 [北机子bath转南机子.spec](北机子bath转南机子.spec)，图标使用 [app.ico](app.ico)。

> 提示：打包前执行 `build.bat` 会自动清理并重新生成 `build\` 中间目录。

## 已清理的旧文件

- **`convert_cnc差点.py`**、**`convert_cnc精度万分之三.py`** — 旧版转换脚本（公式分别为 `Xn = -(Yb - 0.5447)`、`Xn = -(Yb - 0)`），已被 `batch_convert_cnc.py` 取代，已从仓库删除。
- **`build\`** — PyInstaller 打包中间产物目录（Analysis、PYZ、localpycs 等），已删除；执行 `build.bat` 时会自动重新生成，无需保留或提交。

> 保留：`dist\北机子bath转南机子.exe`（打包交付产物）、`build.bat`、`北机子bath转南机子.spec`、`app.ico`。
