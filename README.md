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
│   ├── main.py                 # 主入口脚本
│   ├── RTLAnalysis.py          # RTL 分析模块
│   └── TestbenchGen.py         # 测试平台生成模块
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

```bash
# 分析并生成测试平台（默认使用bin2bcd_add3.sv）
make testbench

# 指定输入文件
make testbench RTL_FILE=rtl/your_module.v

# 仅运行 Verilog 分析，并保存JSON分析结果
make analyze RTL_FILE=rtl/your_module.sv

# 分析并生成测试平台（保存所有中间文件）
make testbench-full RTL_FILE=rtl/your_module.v

# 分析并生成测试平台（保存所有中间文件，并打印调试信息）
make testbench-debug RTL_FILE=rtl/your_module.v

# 清空输出目录
make clean

# 显示帮助
make help
```

### 2. 直接运行脚本

#### 分析 Verilog/SystemVerilog 文件并生成测试平台

```bash
uv run python src/main.py --input rtl/your_module.v --output output
```

#### 命令行参数

| 参数 | 必选 | 说明 |
|------|------|------|
| `--input` | 是 | 输入的 Verilog/SystemVerilog 文件路径 |
| `--output` | 是 | 输出目录路径 |
| `--debug` | 否 | 调试模式，打印详细信息 |
| `--save-json` | 否 | 保存 JSON 分析结果文件 |
| `--save-ast` | 否 | 保存 AST 树文件 |
| `--no-tb` | 否 | 不生成测试平台（默认生成） |

#### 示例

```bash
# 基本用法：分析并生成测试平台
uv run python src/main.py --input rtl/my_module.v --output output

# 调试模式
uv run python src/main.py --input rtl/my_module.v --output output --debug

# 仅分析，不生成测试平台
uv run python src/main.py --input rtl/my_module.v --output output --save-json --no-tb

# 保存所有中间文件
uv run python src/main.py --input rtl/my_module.v --output output --save-json --save-ast
```

### 3. 作为模块使用

```python
from RTLAnalysis import analyze_with_slang
from TestbenchGen import generate_testbench_str

# 分析 RTL 文件
result, ast_data = analyze_with_slang("rtl/my_module.v", debug=True)

# 生成测试平台字符串
testbench_str = generate_testbench_str(result)

# 保存到文件
with open("output/test_my_module.sv", "w") as f:
    f.write(testbench_str)
```

## 输出文件

| 文件 | 说明 |
|------|------|
| `test_*.sv` | 自动生成的测试平台文件 |
| `*_analysis.json` | Verilog 模块分析结果（使用 `--save-json` 时） |
| `*_ast.json` | AST 树（使用 `--save-ast` 时） |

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

## 生成的测试平台示例

```verilog
`timescale 1ns / 1ps
/*------------------------------------------------
Testbench file made by JSONTestbenchGen.py
------------------------------------------------*/

module test_bin2bcd_add3 ();

  // Parameters
  parameter W = 12;

  //Port Signals
  reg [W-1:0] i_data_bin;
  wire [W+(W-4)/3+(4-W%4):0] o_data_bcd;

  //TODO!:ADD Internal signals declaration for debug

  //TODO!:ADD Clock generation if necessary

  initial begin
    // Initialize signals
    i_data_bin = 'd0;

    //TODO!: Apply test input patterns and stimulus to DUT

  end

  //TODO!: Monitor signals by $display()

  bin2bcd_add3 #(
      .W(W)
  ) inst_bin2bcd_add3 (
      .i_data_bin(i_data_bin),
      .o_data_bcd(o_data_bcd)
  );

  //TODO!: Connect internal signals for debug

endmodule
```

## 支持的特性

- ANSI 和非 ANSI 风格端口声明
- 参数化模块
- 参数化位宽表达式（支持 +、-、*、/、% 运算）
- 模块实例化及参数覆盖
- SystemVerilog 语法

## 模块 API

### RTLAnalysis.py

```python
def analyze_with_slang(file_path, debug=False) -> tuple[dict, dict]:
    """分析 Verilog/SystemVerilog 文件
    
    Args:
        file_path: RTL 文件路径
        debug: 是否打印调试信息
    
    Returns:
        (result, ast_data): 分析结果字典和 AST 数据
    """
```

### TestbenchGen.py

```python
def generate_testbench_str(data) -> str:
    """根据分析结果生成测试平台字符串
    
    Args:
        data: 包含 module_name, parameters, ports 等字段的字典
    
    Returns:
        生成的测试平台代码字符串
    """
```
