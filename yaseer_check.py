"""«افحص»: يجد المشاكل قبل التشغيل."""
import ast
from yaseer_effects import OWNER, SERVICES

def declared(f):
    for d in f.decorator_list:
        if isinstance(d, ast.Call) and getattr(d.func, 'id', '') == '_needs':
            return {a.value for a in d.args}
    return set()

def check_tree(tree, builtins):
    """يعيد قائمة (السطر، الرسالة)"""
    functions, defined = {}, set()
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            if node.name.startswith('u_'):
                functions.setdefault(node.name, set()).update(declared(node))
                defined.add(node.name)
        elif isinstance(node, ast.arg): defined.add(node.arg)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store): defined.add(node.id)
    problems = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id.startswith('u_'):
            if node.id not in defined and node.id[2:] not in builtins:
                problems.append((node.lineno, f'اسم غير معروف: «{node.id[2:]}»'))

    def visit(node, have, local):
        if isinstance(node, ast.FunctionDef) and node.name.startswith('u_'):
            have = declared(node)
            local = {a.arg for a in node.args.args} | {
                n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
        if (have is not None and isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)
                and node.id.startswith('u_') and node.id not in local):
            name = node.id[2:]
            if node.id in functions: missing = functions[node.id] - have
            else: missing = {OWNER[name]} - have if name in OWNER else set()
            if missing:
                problems.append((node.lineno, f"«{name}» تحتاج «{'، '.join(sorted(missing))}»، والدالة لا تعلن ذلك"))
        for child in ast.iter_child_nodes(node):
            visit(child, have, local)

    visit(tree, None, set())
    return sorted(set(problems))
