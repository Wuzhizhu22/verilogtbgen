.PHONY: all clean analyze testbench

# 默认参数
RTL_FILE ?= rtl/gray2binary.v

OUTPUT_DIR ?= output

# 获取文件基名
RTL_BASENAME = $(notdir $(basename $(RTL_FILE)))
JSON_FILE = $(OUTPUT_DIR)/$(RTL_BASENAME)_analysis.json
TESTBENCH_FILE = $(OUTPUT_DIR)/test_$(RTL_BASENAME).sv

# 默认目标
all: analyze testbench

# 清空 output 文件夹
clean:
	@echo "清空 output 文件夹..."
	@rm -rf $(OUTPUT_DIR)
	@mkdir -p $(OUTPUT_DIR)
	@echo "完成！"

# 运行 Verilog 分析
analyze:
	@echo "运行 Verilog 分析..."
	@echo "输入文件: $(RTL_FILE)"
	@echo "输出目录: $(OUTPUT_DIR)"
	uv run verilogtbgen-analyze $(RTL_FILE) $(OUTPUT_DIR)

# 生成测试平台（基于 JSON 数据）
testbench: analyze
	@echo "生成测试平台..."
	@echo "JSON 文件: $(JSON_FILE)"
	@echo "输出文件: $(TESTBENCH_FILE)"
	uv run python src/JSONTestbenchGen.py $(JSON_FILE) $(TESTBENCH_FILE)

# 显示帮助
help:
	@echo "可用的 make 命令："
	@echo "  make clean                      - 清空 output 文件夹"
	@echo "  make analyze                    - 运行 Verilog 分析（默认文件）"
	@echo "  make analyze RTL_FILE=xxx.v     - 分析指定的 Verilog 文件"
	@echo "  make testbench                  - 生成测试平台（默认文件）"
	@echo "  make testbench RTL_FILE=xxx.v   - 为指定文件生成测试平台"
	@echo "  make all                        - 默认目标，运行分析"
	@echo "  make help                       - 显示帮助信息"
	@echo ""
	@echo "示例："
	@echo "  make analyze"
	@echo "  make analyze RTL_FILE=rtl/ne_fp_ffp_mul.v"
	@echo "  make testbench RTL_FILE=rtl/DW02_mult.v"
