import ast
import operator
import re
from collections import Counter

_ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def _safe_eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_OPERATORS:
        return _ALLOWED_OPERATORS[type(node.op)](_safe_eval(node.left), _safe_eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_OPERATORS:
        return _ALLOWED_OPERATORS[type(node.op)](_safe_eval(node.operand))
    raise ValueError("Expression contains unsupported syntax")


def calculate(expression: str) -> str:
    cleaned = re.sub(r"(?i)^(calculate|compute|solve)\s*:?\s*", "", expression).strip()
    if not cleaned or len(cleaned) > 120:
        raise ValueError("Provide a short arithmetic expression")
    parsed = ast.parse(cleaned, mode="eval")
    return f"Calculation result: {_safe_eval(parsed.body)}"


def summarize(text: str) -> str:
    clean = " ".join(text.strip().split())
    if not clean:
        return "No text supplied."
    return f"Summary: {clean[:220]}{'...' if len(clean) > 220 else ''}"


def extract_keywords(text: str) -> str:
    stopwords = {
        "the", "and", "for", "with", "that", "this", "from", "your",
        "into", "using", "are", "was", "were", "have", "has"
    }
    words = [w.lower() for w in re.findall(r"[A-Za-z][A-Za-z0-9_-]+", text)]
    words = [w for w in words if len(w) > 2 and w not in stopwords]
    ranked = [word for word, _ in Counter(words).most_common(8)]
    return "Keywords: " + (", ".join(ranked) if ranked else "none")


def choose_tool(prompt: str) -> str:
    lower = prompt.lower().strip()
    if lower.startswith(("calculate", "compute", "solve")):
        return "calculator"
    if lower.startswith(("keywords", "extract keywords", "keyword")):
        return "keyword_extractor"
    return "summarizer"


def execute_tool(tool_name: str, prompt: str) -> str:
    if tool_name == "calculator":
        return calculate(prompt)
    if tool_name == "keyword_extractor":
        return extract_keywords(prompt)
    return summarize(prompt)
