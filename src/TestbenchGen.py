def generate_testbench_str(data):
    """根据分析结果字典生成 testbench 字符串

    Args:
        data: 包含 module_name, parameters, ports 等字段的字典
              格式与 analyze_with_slang 返回的 result 相同

    Returns:
        str: 生成的 testbench 代码字符串
    """
    module_name = data["module_name"]
    parameters = data.get("parameters", {})
    ports = data["ports"]

    tb_module_name = f"test_{module_name}"
    inst_name = f"inst_{module_name}"

    lines = []
    lines.append("`timescale 1ns / 1ps")
    lines.append("/*------------------------------------------------")
    lines.append("Testbench file made by JSONTestbenchGen.py")
    lines.append("------------------------------------------------*/")
    lines.append("")
    lines.append("")
    lines.append(f"module {tb_module_name} ();")
    lines.append("")

    if parameters:
        lines.append("  // Parameters")
        for param_name, param_value in parameters.items():
            lines.append(f"  parameter {param_name} = {param_value};")
        lines.append("")

    lines.append("  //Port Signals")
    for port in ports:
        port_name = port["name"]
        direction = port["direction"]
        width = port["width"]

        if direction == "input":
            if width == "1":
                lines.append(f"  reg {port_name};")
            else:
                lines.append(f"  reg {width} {port_name};")
        else:
            if width == "1":
                lines.append(f"  wire {port_name};")
            else:
                lines.append(f"  wire {width} {port_name};")

    lines.append("")
    lines.append("  //TODO!:ADD Internal signals declaration for debug")
    lines.append("")
    lines.append("  //TODO!:ADD Clock generation if necessary")
    lines.append("")

    lines.append("  initial begin")
    lines.append("    // Initialize signals")

    for port in ports:
        if port["direction"] == "input":
            port_name = port["name"]
            lines.append(f"    {port_name} = 'd0;")

    lines.append("")
    lines.append("    //TODO!: Apply test input patterns and stimulus to DUT")
    lines.append("")
    lines.append("  end")
    lines.append("")
    lines.append("  //TODO!: Monitor signals by $display()")
    lines.append("")

    module_inst = f"  {module_name}"
    if parameters:
        module_inst += " #(\n"
        param_list = list(parameters.keys())
        for i, param_name in enumerate(param_list):
            if i < len(param_list) - 1:
                module_inst += f"      .{param_name}({param_name}),\n"
            else:
                module_inst += f"      .{param_name}({param_name})\n"
        module_inst += "  )"

    module_inst += f" {inst_name} (\n"
    for i, port in enumerate(ports):
        port_name = port["name"]
        if i < len(ports) - 1:
            module_inst += f"      .{port_name}({port_name}),\n"
        else:
            module_inst += f"      .{port_name}({port_name})\n"
    module_inst += "  );"

    lines.append(module_inst)
    lines.append("")
    lines.append("  //TODO!: Connect internal signals for debug")
    lines.append("")
    lines.append("endmodule")

    return "\n".join(lines)
