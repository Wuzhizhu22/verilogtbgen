.PHONY: all clean analyze testbench testbench-full testbench-debug help

RTL_FILE ?= rtl/bin2bcd_add3.sv
OUTPUT_DIR ?= output

RTL_BASENAME = $(notdir $(basename $(RTL_FILE)))
JSON_FILE = $(OUTPUT_DIR)/$(RTL_BASENAME)_analysis.json
TESTBENCH_FILE = $(OUTPUT_DIR)/test_$(RTL_BASENAME).sv

all: testbench

clean:
	@echo "清空 output 文件夹..."
	@rm -rf $(OUTPUT_DIR)
	@mkdir -p $(OUTPUT_DIR)
	@echo "完成！"

analyze:
	@echo "仅运行 Verilog 分析，并保存JSON分析结果..."
	@echo "输入文件: $(RTL_FILE)"
	@echo "输出目录: $(OUTPUT_DIR)"
	@mkdir -p $(OUTPUT_DIR)
	uv run python src/main.py --input $(RTL_FILE) --output $(OUTPUT_DIR) --save-json --no-tb

testbench:
	@echo "分析 RTL 并生成测试平台..."
	@echo "输入文件: $(RTL_FILE)"
	@echo "输出目录: $(OUTPUT_DIR)"
	@mkdir -p $(OUTPUT_DIR)
	uv run python src/main.py --input $(RTL_FILE) --output $(OUTPUT_DIR)

testbench-full:
	@echo "分析 RTL 并生成测试平台 (保存所有中间文件)..."
	@echo "输入文件: $(RTL_FILE)"
	@echo "输出目录: $(OUTPUT_DIR)"
	@mkdir -p $(OUTPUT_DIR)
	uv run python src/main.py --input $(RTL_FILE) --output $(OUTPUT_DIR) --save-json --save-ast

testbench-debug:
	@echo "分析 RTL 并生成测试平台（调试模式）..."
	@echo "输入文件: $(RTL_FILE)"
	@echo "输出目录: $(OUTPUT_DIR)"
	@mkdir -p $(OUTPUT_DIR)
	uv run python src/main.py --input $(RTL_FILE) --output $(OUTPUT_DIR) --debug --save-json --save-ast

help:
	@echo "可用的 make 命令："
	@echo ""
	@echo "  make clean                      - 清空 output 文件夹"
	@echo "  make analyze                    - 仅运行 Verilog 分析，并保存JSON分析结果"
	@echo "  make testbench                   - 分析并生成测试平台（默认）"
	@echo "  make testbench-full             - 分析并生成测试平台（保存所有中间文件）"
	@echo "  make testbench-debug            - 分析并生成测试平台（保存所有中间文件，并打印调试信息）"

	@echo ""
	@echo "参数说明："
	@echo "  RTL_FILE=xxx.v                  - 指定输入的 Verilog 文件"
	@echo "  OUTPUT_DIR=xxx                  - 指定输出目录"
	@echo ""
	@echo "示例："
	@echo "  make testbench"
	@echo "  make testbench RTL_FILE=rtl/my_module.v OUTPUT_DIR=output"
