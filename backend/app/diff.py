from typing import List, Dict

def tokenize(text: str) -> List[str]:
    return text.split()

def diff_tokens(a: List[str], b: List[str]) -> List[Dict]:
    i, j = 0, 0
    ops = []
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            start_i, start_j = i, j
            while i < len(a) and j < len(b) and a[i] == b[j]:
                i += 1; j += 1
            ops.append({'op': 'equal', 'a': a[start_i:i], 'b': b[start_j:j]})
        else:
            if i < len(a) and j < len(b):
                ops.append({'op': 'replace', 'a': [a[i]], 'b': [b[j]]})
                i += 1; j += 1
            elif j < len(b):
                ops.append({'op': 'insert', 'a': [], 'b': [b[j]]}); j += 1
            else:
                ops.append({'op': 'delete', 'a': [a[i]], 'b': []}); i += 1
    if i < len(a): ops.append({'op': 'delete', 'a': a[i:], 'b': []})
    if j < len(b): ops.append({'op': 'insert', 'a': [], 'b': b[j:]})
    edits = sum(len(x.get('a', [])) + len(x.get('b', [])) for x in ops if x['op'] != 'equal')
    distance = edits / max(1, (len(a) + len(b)) / 2)
    return ops, distance

def compute_diff(text_from: str, text_to: str) -> dict:
    a = tokenize(text_from)
    b = tokenize(text_to)
    ops, distance = diff_tokens(a, b)
    return {'ops': ops, 'distance': distance}
