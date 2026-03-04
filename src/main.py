import os
import sys
import json
import re
from pyverilog.vparser.parser import parse
from pyverilog.ast_code_generator.codegen import ASTCodeGenerator


def evaluate_simple_expr(expr):
    """计算简单的算术表达式（只支持 +、- 和整数）"""
    try:
        expr = expr.strip()

        def replace_whitespace(match):
            return match.group(0).replace(" ", "")

        expr = re.sub(r"\[[^\]]*\]", lambda m: "[" + replace_whitespace(m) + "]", expr)

        expr = expr.replace("[", "").replace("]", "")

        if ":" in expr:
            parts = expr.split(":")
            left = parts[0].strip()
            right = parts[1].strip()

            try:
                left_val = eval(left)
                right_val = eval(right)
                return f"[{left_val}:{right_val}]"
            except:
                return f"[{expr}]"
        else:
            try:
                val = eval(expr)
                return str(val)
            except:
                return expr
    except:
        return expr


def get_width_str(width_node):
    if width_node is None:
        return "1"
    try:
        codegen = ASTCodeGenerator()
        return codegen.visit(width_node)
    except:
        return str(width_node)


def analyze_verilog_file(file_path, debug=0):
    if debug:
        print(f"分析文件: {file_path}\n")
        print("=" * 80)

    import os
    import sys

    original_cwd = os.getcwd()

    src_dir = os.path.dirname(__file__)
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)
    os.chdir(src_dir)

    try:
        ast, directives = parse([file_path])
    finally:
        os.chdir(original_cwd)

    module_name = None
    ports = []
    instances = []
    parameters = {}

    def traverse(node, indent=0):
        nonlocal module_name, ports, instances, parameters

        node_type = node.__class__.__name__
        prefix = "  " * indent

        if node_type == "ModuleDef":
            module_name = node.name
            if debug:
                print(f"{prefix}[模块] {module_name}")

        elif node_type == "Parameter":
            param_name = node.name
            param_value = None
            if hasattr(node, "children"):
                for child in node.children():
                    if child.__class__.__name__ == "Rvalue" and hasattr(child, "children"):
                        for rchild in child.children():
                            if rchild.__class__.__name__ == "IntConst":
                                param_value = str(rchild.value) if hasattr(rchild, "value") else None
            parameters[param_name] = param_value
            if debug:
                print(f"{prefix}[参数] {param_name} = {param_value}")

        elif node_type in ["Input", "Output", "Inout"]:
            width_str = get_width_str(node.width) if hasattr(node, "width") else "1"
            port_info = {"name": node.name, "direction": node_type, "width": width_str}
            ports.append(port_info)

            display_width = width_str
            if width_str != "1":
                for param_name, param_value in parameters.items():
                    if param_value is not None:
                        display_width = display_width.replace(param_name, param_value)

                display_width = evaluate_simple_expr(display_width)

            if debug:
                if display_width == "1":
                    print(f"{prefix}[端口] {port_info['direction']} {port_info['name']}")
                else:
                    print(f"{prefix}[端口] {port_info['direction']} {port_info['name']} {display_width}")

        elif node_type == "Instance":
            inst_info = {"module": node.module, "instance": node.name}
            instances.append(inst_info)
            if debug:
                print(f"{prefix}[实例] {inst_info['module']} u_{inst_info['instance']}")

        for child in node.children():
            traverse(child, indent + 1)

    traverse(ast)

    if debug:
        print("\n" + "=" * 80)
        print("统计信息:")
        print(f"  - 模块名: {module_name}")
        print(f"  - 参数数量: {len(parameters)}")
        print(f"  - 端口数量: {len(ports)}")
        print(f"  - 子模块实例数量: {len(instances)}")
        print("\n" + "=" * 80)

    return {"module_name": module_name, "parameters": parameters, "ports": ports, "instances": instances}


def save_analysis_result(result, output_path, debug=0):
    """保存分析结果为 JSON 格式"""
    parameters = result.get("parameters", {})

    ports_with_resolved_width = []
    for port in result["ports"]:
        port_data = {"name": port["name"], "direction": port["direction"], "width": port["width"]}

        resolved_width = port["width"]
        if resolved_width != "1":
            for param_name, param_value in parameters.items():
                if param_value is not None:
                    resolved_width = resolved_width.replace(param_name, param_value)

            resolved_width = evaluate_simple_expr(resolved_width)

            if resolved_width != port["width"]:
                port_data["default_width"] = resolved_width

        ports_with_resolved_width.append(port_data)

    data = {
        "module_name": result["module_name"],
        "parameters": parameters,
        "ports": ports_with_resolved_width,
        "instances": result["instances"],
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    if debug:
        print(f"已保存分析结果到: {output_path}")


def main():
    base_dir = os.path.dirname(os.path.dirname(__file__))

    argv = sys.argv[1:]
    debug = 0

    if len(argv) > 0 and argv[0] in ["--debug", "-d"]:
        debug = 1
        argv = argv[1:]

    if len(argv) < 1:
        print("参数太少，命令格式应该是：")
        print("python main.py [--debug|-d] <输入文件> [输出目录]")
        print("示例：")
        print("  python main.py rtl/gray2binary.v output")
        print("  python main.py --debug rtl/gray2binary.v output")
        sys.exit(1)

    rtl_file = argv[0]
    if not os.path.isabs(rtl_file):
        rtl_file = os.path.join(base_dir, rtl_file)

    if not os.path.exists(rtl_file):
        print(f"错误: 找不到文件 {rtl_file}")
        sys.exit(1)

    if len(argv) >= 2:
        output_dir = argv[1]
        if not os.path.isabs(output_dir):
            output_dir = os.path.join(base_dir, output_dir)
    else:
        output_dir = os.path.join(base_dir, "output")

    os.makedirs(output_dir, exist_ok=True)

    result = analyze_verilog_file(rtl_file, debug=debug)

    if debug:
        print("\n详细信息:")

        parameters = result.get("parameters", {})
        if parameters:
            print("\n参数列表:")
            for param_name, param_value in parameters.items():
                print(f"  - {param_name} = {param_value}")

        print("\n端口列表:")
        for port in result["ports"]:
            display_width = port["width"]
            if display_width != "1":
                for param_name, param_value in parameters.items():
                    if param_value is not None:
                        display_width = display_width.replace(param_name, param_value)

                display_width = evaluate_simple_expr(display_width)

            if display_width == "1":
                print(f"  - {port['direction']} {port['name']}")
            else:
                if display_width != port["width"]:
                    print(f"  - {port['direction']} {port['name']} {port['width']} (默认值: {display_width})")
                else:
                    print(f"  - {port['direction']} {port['name']} {port['width']}")

        print("\n子模块实例:")
        for inst in result["instances"]:
            print(f"  - {inst['module']}")

        print("\n" + "=" * 80)
        print("保存文件...")

    rtl_basename = os.path.splitext(os.path.basename(rtl_file))[0]
    analysis_file = os.path.join(output_dir, f"{rtl_basename}_analysis.json")
    save_analysis_result(result, analysis_file, debug=debug)

    if debug:
        print("\n" + "=" * 80)
        print("所有文件已保存完成！")


if __name__ == "__main__":
    main()
