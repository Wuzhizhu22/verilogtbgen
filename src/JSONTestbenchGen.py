# ----------------------------------------------------------
# coding=utf-8
# Testbench generator for Verilog modules
# ----------------------------------------------------------
import sys
import json
import os


def generate_testbench(json_file, output_file):
    """根据 JSON 分析结果生成测试平台"""

    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    module_name = data["module_name"]
    parameters = data.get("parameters", {})
    ports = data["ports"]

    tb_module_name = f"test_{module_name}"
    inst_name = f"inst_{module_name}"

    with open(output_file, "w", encoding="utf-8") as f:
        f.write("`timescale 1ns / 1ps\n")
        f.write("/*------------------------------------------------\n")
        f.write("Testbench file made by JSONTestbenchGen.py\n")
        f.write("------------------------------------------------*/\n\n\n")

        f.write(f"module {tb_module_name} ();\n\n")

        if parameters:
            f.write("  // Parameters\n")
            for param_name, param_value in parameters.items():
                f.write(f"  parameter {param_name} = {param_value};\n")
            f.write("\n")

        f.write("  //Port Signals\n")
        for port in ports:
            port_name = port["name"]
            direction = port["direction"]
            width = port["width"]

            if direction == "input":
                if width == "1":
                    f.write(f"  reg {port_name};\n")
                else:
                    f.write(f"  reg {width} {port_name};\n")
            else:
                if width == "1":
                    f.write(f"  wire {port_name};\n")
                else:
                    f.write(f"  wire {width} {port_name};\n")

        f.write("\n")
        f.write("  //TODO!:ADD Internal signals declaration for debug\n\n")
        f.write("  //TODO!:ADD Clock generation if necessary\n\n")

        f.write("  initial begin\n")
        f.write("    // Initialize signals\n")

        for port in ports:
            if port["direction"] == "input":
                port_name = port["name"]
                f.write(f"    {port_name} = 'd0;\n")

        f.write("\n")
        f.write("    //TODO!: Apply test input patterns and stimulus to DUT\n\n")
        f.write("  end\n\n")

        f.write("  //TODO!: Monitor signals by $display()\n\n")

        f.write(f"  {module_name}")
        if parameters:
            f.write(" #(\n")
            param_list = list(parameters.keys())
            for i, param_name in enumerate(param_list):
                if i < len(param_list) - 1:
                    f.write(f"      .{param_name}({param_name}),\n")
                else:
                    f.write(f"      .{param_name}({param_name})\n")
            f.write("  )")

        f.write(f" {inst_name} (\n")

        for i, port in enumerate(ports):
            port_name = port["name"]
            if i < len(ports) - 1:
                f.write(f"      .{port_name}({port_name}),\n")
            else:
                f.write(f"      .{port_name}({port_name})\n")

        f.write("  );\n\n")

        f.write("  //TODO!: Connect internal signals for debug\n\n")

        f.write("endmodule\n")

    print(f"测试平台已生成: {output_file}")


def main():
    argv = sys.argv[1:]
    if len(argv) < 2:
        print("参数太少，命令格式应该是：")
        print("python JSONTestbenchGen.py <JSON文件> <输出文件>")
        print("示例：")
        print("  python JSONTestbenchGen.py output/gray2binary_analysis.json output/test_gray2binary.v")
        sys.exit(1)
    elif len(argv) > 2:
        print("参数太多，命令格式应该是：")
        print("python JSONTestbenchGen.py <JSON文件> <输出文件>")
        sys.exit(1)

    json_file = argv[0]
    output_file = argv[1]

    if not os.path.exists(json_file):
        print(f"错误: 找不到 JSON 文件 {json_file}")
        sys.exit(1)

    generate_testbench(json_file, output_file)


if __name__ == "__main__":
    main()
