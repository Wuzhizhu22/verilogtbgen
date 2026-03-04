# VerilogTBGen

一个基于 PyVerilog 的用于分析 Verilog 文件并自动生成测试平台的脚本工具。

## 功能

- **Verilog 结构分析**：提取模块名、端口、参数和子模块实例
- **测试平台自动生成**：基于分析结果自动生成 Verilog testbench
- **JSON 输出**：将分析结果保存为 JSON 格式
- **Makefile 支持**：一键执行分析和测试平台生成

## 项目结构

```
verilogtbgen/
├── rtl/              # Verilog 源文件目录
├── src/              # 源代码
│   ├── __init__.py   # 包标识文件
│   ├── main.py       # Verilog 分析脚本
│   └── JSONTestbenchGen.py  # 测试平台生成脚本
├── output/           # 输出目录（自动创建）
├── Makefile          # 构建脚本
└── pyproject.toml    # 项目配置
```

## 安装

确保已安装 `uv` 包管理器，然后运行：

```bash
cd verilogtbgen
uv sync
```

## 使用方法

### 1. 使用 Makefile（推荐）

#### 分析默认文件并生成测试平台

```bash
make testbench
```

#### 指定输入文件

```bash
make testbench RTL_FILE=rtl/your_module.v
```

#### 清空输出目录

```bash
make clean
```

### 2. 直接运行脚本

#### 分析 Verilog 文件

```bash
uv run python src/main.py rtl/gray2binary.v output
```

带 debug 模式：

```bash
uv run python src/main.py --debug rtl/gray2binary.v output
```

#### 生成测试平台

```bash
uv run python src/JSONTestbenchGen.py output/gray2binary_analysis.json output/test_gray2binary.sv
```

## 输出文件

| 文件              | 说明                   |
| ----------------- | ---------------------- |
| `*_analysis.json` | Verilog 模块分析结果   |
| `test_*.sv`       | 自动生成的测试平台文件 |
