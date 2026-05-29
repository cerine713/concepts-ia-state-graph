import xml.etree.ElementTree as ET
import sys


# =========================
# Détection automatique du type de problème
# =========================
def detect_problem(var_names):
    if set(var_names) == {"M", "C", "B"}:
        return "missionnaires"
    elif set(var_names) == {"G", "P"}:
        return "seaux"
    elif set(var_names) == {"L", "C", "S", "B"}:
        return "lcs"
    return "unknown"


# =========================
# Génération des noms d'états
# =========================
def format_state(values, problem):
    if problem == "missionnaires":
        m, c, b = values
        side = "G" if b == 1 else "D"
        return f"M{m}C{c}{side}"

    elif problem == "seaux":
        g, p = values
        return f"{g}{p}"

    elif problem == "lcs":
        return "".join(map(str, values))

    return "_".join(map(str, values))


# =========================
# Labels des noeuds
# =========================
def make_label(values, problem, initial, final):
    if problem == "missionnaires":
        m, c, b = values
        md, cd = 5 - m, 5 - c
        side = "Gauche" if b == 1 else "Droite"

        label = ""
        if values == initial:
            label += "INITIAL\n"
        if values == final:
            label += "FINAL\n"

        label += f"MG={m} CG={c}\nMD={md} CD={cd}\nBarque:{side}"
        return label

    elif problem == "seaux":
        g, p = values
        return f"(G = {g} , P = {p})"

    elif problem == "lcs":
        L, C, S, B = values

        left = []
        right = []

        if L == 1: left.append("L")
        else: right.append("L")

        if C == 1: left.append("C")
        else: right.append("C")

        if S == 1: left.append("S")
        else: right.append("S")

        if B == 1: left.append("B")
        else: right.append("B")

        return f"({' '.join(left)} | {' '.join(right)})".replace(" ", "")

    return str(values)


# =========================
# Ordre logique des états
# =========================
def generate_order(problem):
    order = []

    if problem == "missionnaires":
        for m in range(5, -1, -1):
            for c in range(5, -1, -1):
                order.append(f"M{m}C{c}G")
                order.append(f"M{m}C{c}D")

    elif problem == "seaux":
        for g in range(0, 6):
            for p in range(0, 4):
                order.append(f"{g}{p}")

    elif problem == "lcs":
        for i in range(16):
            order.append(format(i, "04b"))

    return order


# =========================
# Conversion XML → DOT
# =========================
def xml_to_dot(xml_file, output_file):
    tree = ET.parse(xml_file)
    root = tree.getroot()

    # variables
    vars_section = root.findall("variables")[0]
    var_ids = [v.attrib["id"] for v in vars_section.findall("var") if "type" not in v.attrib]

    problem = detect_problem([v.replace("i", "").replace("f", "") for v in var_ids if v.startswith("i")])

    # initial / final
    initial = [int(v.text) for v in vars_section.findall("var") if v.attrib["id"].startswith("i")]
    final = [int(v.text) for v in vars_section.findall("var") if v.attrib["id"].startswith("f")]

    # transitions
    matrix = root.find(".//valmatrix")
    transitions = [list(map(int, d.text.split())) for d in matrix.findall("data")]

    edges = []
    nodes = {}

    n = len(initial)

    for t in transitions:
        src_vals = t[:n]
        dst_vals = t[n:]

        src = format_state(src_vals, problem)
        dst = format_state(dst_vals, problem)

        edges.append((src, dst))

        nodes[src] = src_vals
        nodes[dst] = dst_vals

    # =========================
    # Écriture DOT
    # =========================
    with open(output_file, "w") as f:

        # nom du graphe
        if problem == "missionnaires":
            f.write("digraph MissionnairesCannibales {\n")
            f.write("  rankdir=TB;\n")
            f.write('  graph [fontname="Courier", splines=true, overlap=false];\n')
            f.write('  node [fontname="Courier", fontsize=9];\n')
            f.write('  edge [fontname="Courier", fontsize=8];\n\n')

        elif problem == "seaux":
            f.write("digraph Seaux{\n")
            f.write("  graph [fontsize=12, splines=true, overlap=false]\n")
            f.write("  node [shape=circle, fontsize=9]\n")
            f.write("  edge [fontsize=8]\n\n")

        elif problem == "lcs":
            f.write("digraph LoupChevreSalade{\n")
            f.write("  graph [fontsize=12, splines=true, overlap=false]\n")
            f.write("  node [shape=circle,fontsize=9]\n")
            f.write("  edge [fontsize=9, arrowsize=0.8]\n\n")

        # edges (avec labels)
        for s, d in edges:
            f.write(f'  {s} -> {d} [label="t"];\n')

        f.write("\n")

        # ordre des noeuds
        ordered = generate_order(problem)

        for name in ordered:
            if name in nodes:
                values = nodes[name]
                label = make_label(values, problem, initial, final)
                label = label.replace("\n", "\\n")

                if values == initial:
                    f.write(f'  {name} [label="{label}", style=filled, fillcolor=green, fontcolor=white];\n')
                elif values == final:
                    f.write(f'  {name} [label="{label}", style=filled, fillcolor=blue, fontcolor=white];\n')
                else:
                    f.write(f'  {name} [label="{label}"];\n')

        f.write("}\n")

    print("✅ DOT reconstruit PARFAITEMENT")
    print(f"📊 transitions : {len(edges)}")
    print(f"📊 états : {len(nodes)}")


# =========================
# MAIN
# =========================
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python xml_to_dot.py fichier.xml")
        sys.exit(1)

    xml_file = sys.argv[1]
    output_file = xml_file.replace(".xml", "_generated.gv")

    xml_to_dot(xml_file, output_file)