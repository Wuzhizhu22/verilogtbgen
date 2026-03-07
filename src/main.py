import sys
import os
import json
import argparse

from RTLAnalysis import analyze_with_slang
from TestbenchGen import generate_testbench_str


def main():
    parser = argparse.ArgumentParser(
        description="Verilog/SystemVerilog 分析与测试平台生成工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 分析 RTL 并生成测试平台
    python src/main.py --input rtl/my_module.v --output output
        """,
    )

    parser.add_argument("--input", required=True, help="输入的 Verilog/SystemVerilog 文件路径")
    parser.add_argument("--output", required=True, help="输出目录路径")
    parser.add_argument("--debug", action="store_true", help="调试模式, 打印详细信息")
    parser.add_argument("--save-json", action="store_true", help="保存 JSON 文件 (默认关闭)")
    parser.add_argument("--save-ast", action="store_true", help="保存 AST 树 (默认关闭)")
    parser.add_argument("--no-tb", action="store_true", help="不生成测试平台 (默认生成)")

    args = parser.parse_args()

    os.makedirs(args.output, exist_ok=True)

    if not os.path.exists(args.input):
        print(f"错误: 找不到输入文件 {args.input}")
        sys.exit(1)

    if args.debug:
        print("=" * 50)
        print("步骤 1: 分析 RTL 文件")
        print("=" * 50)

    result, ast_data = analyze_with_slang(args.input, debug=args.debug)
    module_name = result["module_name"]

    if args.save_json:
        json_file = os.path.join(args.output, f"{module_name}_analysis.json")
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        if args.debug:
            print(f"\n已保存分析结果到: {json_file}")

    if args.save_ast:
        ast_file = os.path.join(args.output, f"{module_name}_ast.json")
        with open(ast_file, "w", encoding="utf-8") as f:
            json.dump(ast_data, f, ensure_ascii=False, indent=2)
        if args.debug:
            print(f"已保存 AST 树到: {ast_file}")

    if args.debug:
        print("\n" + "=" * 50)
        print("步骤 2: 生成测试平台")
        print("=" * 50)

    if not args.no_tb:
        testbench_file = os.path.join(args.output, f"test_{module_name}.sv")
        testbench_str = generate_testbench_str(result)
        with open(testbench_file, "w", encoding="utf-8") as f:
            f.write(testbench_str)
        if args.debug:
            print(f"\n测试平台已生成: {testbench_file}")


if __name__ == "__main__":
    main()
