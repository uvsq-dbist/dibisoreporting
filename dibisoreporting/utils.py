from os.path import join, split

# conservé pour la biblio

def escape_for_latex(text: str) -> str:
    """
    Escapes all LaTeX special characters in a string.
    """
    latex_special_chars = {
        '#': r'\#',
        '$': r'\$',
        '%': r'\%',
        '&': r'\&',
        '_': r'\_',
        '{': r'\{',
        '}': r'\}',
        '~': r'\textasciitilde{}',
        '^': r'\^{}',
        '\\': r'\textbackslash{}',
        '"': r'\textquotedbl{}',
        '<': r'\textless{}',
        '>': r'\textgreater{}',
    }
    escaped = []
    for char in text:
        if char in latex_special_chars:
            escaped.append(latex_special_chars[char])
        else:
            escaped.append(char)
    return ''.join(escaped)
