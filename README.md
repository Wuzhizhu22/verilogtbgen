# VerilogTBGen

一个基于 pyslang (slang) 的用于分析 Verilog/SystemVerilog 文件并自动生成测试平台的工具。

## 功能

- **Verilog/SystemVerilog 结构分析**：提取模块名、端口、参数和子模块实例
- **测试平台自动生成**：基于分析结果自动生成 SystemVerilog testbench
- **JSON 输出**：将分析结果保存为 JSON 格式，便于后续处理
- **Makefile 支持**：一键执行分析和测试平台生成

## 项目结构

```
verilogtbgen/
├── rtl/                        # Verilog/SystemVerilog 源文件目录
├── src/                        # 源代码
│   ├── __init__.py             # 包标识文件
│   ├── main.py                 # Verilog 分析脚本
│   └── JSONTestbenchGen.py     # 测试平台生成脚本
├── output/                     # 输出目录（自动创建）
├── Makefile                    # 构建脚本
└── pyproject.toml              # 项目配置
```

## 安装

确保已安装 `uv` 包管理器，然后运行：

```bash
cd verilogtbgen
uv sync
```

## 使用方法

### 1. 使用 Makefile（推荐）

#### 分析文件并生成测试平台

```bash
make all
```

#### 指定输入文件

```bash
make testbench RTL_FILE=rtl/your_module.v
```

#### 仅运行分析

```bash
make analyze RTL_FILE=rtl/your_module.sv
```

#### 清空输出目录

```bash
make clean
```

#### 显示帮助

```bash
make help
```

### 2. 直接运行脚本

#### 分析 Verilog/SystemVerilog 文件

```bash
uv run python src/main.py --input rtl/your_module.v --output output
```

开启调试模式：

```bash
uv run python src/main.py --input rtl/your_module.v --output output --debug
```

保存 AST 树：

```bash
uv run python src/main.py --input rtl/your_module.v --output output --save-ast
```

#### 生成测试平台

```bash
uv run python src/JSONTestbenchGen.py output/your_module_analysis.json output/test_your_module.sv
```

## 输出文件

| 文件                  | 说明                         |
| --------------------- | ---------------------------- |
| `*_analysis.json`     | Verilog 模块分析结果         |
| `*_ast.json`          | AST 树（使用 --save-ast 时） |
| `test_*.sv`           | 自动生成的测试平台文件       |

## JSON 分析结果示例

```json
{
  "module_name": "bin2bcd_add3",
  "parameters": {
    "W": "12"
  },
  "ports": [
    {
      "name": "i_data_bin",
      "direction": "input",
      "width": "[W-1:0]",
      "default_width": "[11:0]"
    },
    {
      "name": "o_data_bcd",
      "direction": "output",
      "width": "[W+(W-4)/3+(4-W%4):0]",
      "default_width": "[18:0]"
    }
  ],
  "instances": []
}
```

## 支持的特性

- ANSI 和非 ANSI 风格端口声明
- 参数化模块
- 参数化位宽表达式（支持 +、-、*、/、% 运算）
- 模块实例化及参数覆盖
- SystemVerilog 语法
