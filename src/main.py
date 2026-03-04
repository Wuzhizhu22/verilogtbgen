import pyslang
import json
import os
import re


def evaluate_simple_expr(expr):
    """计算简单的算术表达式（支持 +、-、*、/、% 和整数）"""
    try:
        expr = expr.strip()

        def replace_whitespace(match):
            return match.group(0).replace(" ", "")

        expr = re.sub(r"\[[^\]]*\]", lambda m: "[" + replace_whitespace(m) + "]", expr)

        expr = expr.replace("[", "").replace("]", "")

        expr = re.sub(r"(\d+)\s*/\s*(\d+)", r"\1//\2", expr)

        if ":" in expr:
            parts = expr.split(":")
            left = parts[0].strip()
            right = parts[1].strip()

            try:
                left_val = eval(left)
                right_val = eval(right)
                return f"[{int(left_val)}:{int(right_val)}]"
            except:
                return f"[{expr}]"
        else:
            try:
                val = eval(expr)
                return str(int(val))
            except:
                return expr
    except:
        return expr


def substitute_params(expr, params):
    """将参数替换到表达式中"""
    if not expr:
        return expr
    result = expr
    for param_name, param_value in params.items():
        result = result.replace(param_name, param_value)
    return result


def has_params(expr, params):
    """检查表达式是否包含参数"""
    if not expr:
        return False
    for param_name in params.keys():
        if param_name in expr:
            return True
    return False


def calculate_default_width(width_expr, params):
    """计算默认位宽"""
    if not width_expr:
        return ""
    substituted = substitute_params(width_expr, params)
    return evaluate_simple_expr(substituted)


def expr_to_str(expr):
    if not expr:
        return ""
    kind = expr.get("kind", "")
    if kind == "IntegerLiteralExpression":
        return expr.get("literal", {}).get("text", "")
    elif kind == "IdentifierName":
        return expr.get("identifier", {}).get("text", "")
    elif kind == "ParenthesizedExpression":
        inner = expr_to_str(expr.get("expression", {}))
        return f"({inner})"
    elif kind == "SubtractExpression":
        left = expr_to_str(expr.get("left", {}))
        right = expr_to_str(expr.get("right", {}))
        return f"{left}-{right}"
    elif kind == "AddExpression":
        left = expr_to_str(expr.get("left", {}))
        right = expr_to_str(expr.get("right", {}))
        return f"{left}+{right}"
    elif kind == "MultiplyExpression":
        left = expr_to_str(expr.get("left", {}))
        right = expr_to_str(expr.get("right", {}))
        return f"{left}*{right}"
    elif kind == "DivideExpression":
        left = expr_to_str(expr.get("left", {}))
        right = expr_to_str(expr.get("right", {}))
        return f"{left}/{right}"
    elif kind == "ModExpression":
        left = expr_to_str(expr.get("left", {}))
        right = expr_to_str(expr.get("right", {}))
        return f"{left}%{right}"
    return ""


def get_width_from_dimension(dim_node):
    if not dim_node:
        return ""
    specifier = dim_node.get("specifier", {})
    if specifier.get("kind") == "RangeDimensionSpecifier":
        selector = specifier.get("selector", {})
        if selector.get("kind") == "SimpleRangeSelect":
            left = selector.get("left", {})
            right = selector.get("right", {})
            left_str = expr_to_str(left)
            right_str = expr_to_str(right)
            if left_str and right_str:
                return f"[{left_str}:{right_str}]"
    return ""


def extract_ansi_ports(data, params):
    ports = []

    def find_ansi_ports(node):
        if isinstance(node, dict):
            kind = node.get("kind", "")
            if kind == "AnsiPortList":
                port_list = node.get("ports", [])
                for item in port_list:
                    if isinstance(item, dict):
                        port_kind = item.get("kind", "")
                        if port_kind == "ImplicitAnsiPort":
                            header = item.get("header", {})
                            declarator = item.get("declarator", {})

                            direction = header.get("direction", {}).get("text", "")
                            data_type = header.get("dataType", {})
                            dimensions = data_type.get("dimensions", [])

                            width = ""
                            if dimensions:
                                width = get_width_from_dimension(dimensions[0])

                            if not width:
                                width = "1"

                            port_info = {
                                "name": declarator.get("name", {}).get("text", ""),
                                "direction": direction,
                                "width": width,
                            }

                            if has_params(width, params):
                                port_info["default_width"] = calculate_default_width(width, params)

                            if port_info["name"]:
                                ports.append(port_info)
                return
            for value in node.values():
                find_ansi_ports(value)
        elif isinstance(node, list):
            for item in node:
                find_ansi_ports(item)

    find_ansi_ports(data)
    return ports


def extract_non_ansi_ports(data, params):
    ports = []

    def find_ports(node):
        if isinstance(node, dict):
            kind = node.get("kind", "")
            if kind == "PortDeclaration":
                header = node.get("header", {})
                declarators = node.get("declarators", [])
                data_type = header.get("dataType", {})
                dimensions = data_type.get("dimensions", [])

                direction = header.get("direction", {}).get("text", "")

                width = ""
                if dimensions:
                    width = get_width_from_dimension(dimensions[0])

                if not width:
                    width = "1"

                default_width = calculate_default_width(width, params)

                for decl in declarators:
                    port_name = decl.get("name", {}).get("text", "")
                    if port_name:
                        port_info = {"name": port_name, "direction": direction, "width": width}

                        if has_params(width, params):
                            port_info["default_width"] = calculate_default_width(width, params)

                        ports.append(port_info)
                return
            for value in node.values():
                find_ports(value)
        elif isinstance(node, list):
            for item in node:
                find_ports(item)

    find_ports(data)
    return ports


def extract_ports_from_syntax_tree(data, params):
    ansi_ports = extract_ansi_ports(data, params)
    if ansi_ports:
        return ansi_ports
    return extract_non_ansi_ports(data, params)


def extract_parameters_from_syntax_tree(data):
    params = {}

    def find_params(node):
        if isinstance(node, dict):
            kind = node.get("kind", "")
            if kind == "ParameterDeclaration":
                declarators = node.get("declarators", [])
                for decl in declarators:
                    name = decl.get("name", {}).get("text", "")
                    initializer = decl.get("initializer", {})
                    expr = initializer.get("expr", {})
                    if name:
                        value = expr_to_str(expr) if expr else ""
                        params[name] = value
                return
            for value in node.values():
                find_params(value)
        elif isinstance(node, list):
            for item in node:
                find_params(item)

    find_params(data)
    return params


def extract_module_name_from_syntax_tree(data):
    def find_module(node):
        if isinstance(node, dict):
            kind = node.get("kind", "")
            if kind == "ModuleDeclaration":
                header = node.get("header", {})
                name = header.get("name", {}).get("text", "")
                return name
            for value in node.values():
                result = find_module(value)
                if result:
                    return result
        elif isinstance(node, list):
            for item in node:
                result = find_module(item)
                if result:
                    return result
        return None

    return find_module(data)


def extract_instances_from_syntax_tree(data):
    instances = []

    def find_instances(node):
        if isinstance(node, dict):
            kind = node.get("kind", "")
            if kind == "HierarchyInstantiation":
                module_type = node.get("type", {}).get("text", "")

                instance_list = node.get("instances", [])
                for inst in instance_list:
                    if inst.get("kind") == "HierarchicalInstance":
                        inst_name = inst.get("decl", {}).get("name", {}).get("text", "")

                        params = {}
                        param_node = node.get("parameters", {})
                        if param_node.get("kind") == "ParameterValueAssignment":
                            param_list = param_node.get("parameters", [])
                            for p in param_list:
                                if p.get("kind") == "NamedParamAssignment":
                                    param_name = p.get("name", {}).get("text", "")
                                    param_expr = p.get("expr", {})
                                    param_value = expr_to_str(param_expr)
                                    if param_name:
                                        params[param_name] = param_value

                        if inst_name and module_type:
                            instances.append(
                                {"module_type": module_type, "instance_name": inst_name, "parameters": params}
                            )
                return
            for value in node.values():
                find_instances(value)
        elif isinstance(node, list):
            for item in node:
                find_instances(item)

    find_instances(data)
    return instances


def analyze_with_slang(file_path, debug=False):
    if debug:
        print(f"分析文件: {file_path}\n")
        print("=" * 80)

    tree = pyslang.SyntaxTree.fromFile(file_path)
    compilation = pyslang.Compilation()
    compilation.addSyntaxTree(tree)

    diagnostics = list(compilation.getAllDiagnostics())
    if diagnostics and debug:
        print(f"\n[诊断信息] ({len(diagnostics)} 条)")
        for diag in diagnostics[:10]:
            print(f"  - {diag}")

    data = json.loads(tree.to_json())

    module_name = extract_module_name_from_syntax_tree(data)
    parameters = extract_parameters_from_syntax_tree(data)
    ports = extract_ports_from_syntax_tree(data, parameters)
    instances = extract_instances_from_syntax_tree(data)

    if debug:
        print(f"\n[模块名] {module_name}")

        print(f"\n[参数]")
        for name, value in parameters.items():
            print(f"  {name} = {value}")

        print(f"\n[端口]")
        for port in ports:
            default_str = f" (default: {port['default_width']})" if "default_width" in port else ""
            print(f"  {port['direction']} {port['name']} {port['width']}{default_str}")

        print(f"\n[实例化]")
        for inst in instances:
            param_str = ", ".join([f"{k}={v}" for k, v in inst["parameters"].items()])
            param_str = f" #({param_str})" if param_str else ""
            print(f"  {inst['module_type']}{param_str} {inst['instance_name']}")

    result = {"module_name": module_name, "parameters": parameters, "ports": ports, "instances": instances}

    if debug:
        print("\n" + "=" * 80)
        print("统计信息:")
        print(f"  - 模块名: {result['module_name']}")
        print(f"  - 参数数量: {len(result['parameters'])}")
        print(f"  - 端口数量: {len(result['ports'])}")
        print(f"  - 实例数量: {len(result['instances'])}")

    return result, data


def main():
    import sys
    import argparse

    parser = argparse.ArgumentParser(description="使用 slang 分析 Verilog/SystemVerilog 文件")
    parser.add_argument("--input", required=True, help="输入的 Verilog/SystemVerilog 文件路径")
    parser.add_argument("--output", required=True, help="输出目录路径")
    parser.add_argument("--debug", action="store_true", help="调试模式")
    parser.add_argument("--save-ast", action="store_true", help="保存 AST 树 (默认关闭)")

    args = parser.parse_args()

    rtl_file = args.input
    output_dir = args.output
    debug = args.debug
    save_ast = args.save_ast

    os.makedirs(output_dir, exist_ok=True)

    result, ast_data = analyze_with_slang(rtl_file, debug=debug)

    rtl_basename = os.path.splitext(os.path.basename(rtl_file))[0]
    output_file = os.path.join(output_dir, f"{rtl_basename}_analysis.json")
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"\n已保存分析结果到: {output_file}")

    if save_ast:
        ast_file = os.path.join(output_dir, f"{rtl_basename}_ast.json")
        with open(ast_file, "w", encoding="utf-8") as f:
            json.dump(ast_data, f, ensure_ascii=False, indent=2)
        print(f"已保存 AST 树到: {ast_file}")


if __name__ == "__main__":
    main()
