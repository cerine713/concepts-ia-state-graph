import re
import sys
import xml.etree.ElementTree as ET


# -----------------------------
# 🔍 Détection du type de problème
# -----------------------------
def detect_problem(state):
    # Missionnaires
    if "M" in state and "C" in state:
        return "missionnaires"

    # Loup → 4 bits EXACTEMENT
    if re.fullmatch(r"[01]{4}", state):
        return "loup"

    # Seaux → 2 chiffres EXACTEMENT
    if re.fullmatch(r"\d{2}", state):
        return "seaux"

    return None


# -----------------------------
# 🔧 Parsing des états
# -----------------------------
def parse_state_missionnaires(state):
    m = int(re.search(r"M(\d+)", state).group(1))
    c = int(re.search(r"C(\d+)", state).group(1))
    b = 1 if "G" in state else 0
    return [m, c, b]


def parse_state_seaux(state):
    return [int(state[0]), int(state[1])]


def parse_state_loup(state):
    return [int(x) for x in state]


# -----------------------------
# 🚀 Conversion principale
# -----------------------------
def dot_to_xml(dot_file, output_xml):

    transitions = []
    problem_type = None

    with open(dot_file, "r", encoding="utf-8") as f:
        for line in f:

            if "->" not in line:
                continue

            match = re.search(r"(\w+)\s*->\s*(\w+)", line)
            if not match:
                continue

            src = match.group(1)
            dst = match.group(2)

            # Détection une seule fois
            if problem_type is None:
                problem_type = detect_problem(src)

            # Parsing selon problème
            if problem_type == "missionnaires":
                s = parse_state_missionnaires(src)
                d = parse_state_missionnaires(dst)

            elif problem_type == "seaux":
                s = parse_state_seaux(src)
                d = parse_state_seaux(dst)

            elif problem_type == "loup":
                s = parse_state_loup(src)
                d = parse_state_loup(dst)

            else:
                continue

            transitions.append(s + d)

    # -----------------------------
    # 🧱 Construction XML
    # -----------------------------
    root = ET.Element("instance", format="Talos")

    values = ET.SubElement(root, "values")
    matrix = ET.SubElement(values, "valmatrix", id="transitions")

    for t in transitions:
        ET.SubElement(matrix, "data").text = " ".join(map(str, t))

    # -----------------------------
    # 📦 Variables
    # -----------------------------
    variables = ET.SubElement(root, "variables")

    # 🔵 Missionnaires
    if problem_type == "missionnaires":
        ET.SubElement(variables, "var", id="iM").text = "5"
        ET.SubElement(variables, "var", id="iC").text = "5"
        ET.SubElement(variables, "var", id="iB").text = "1"

        ET.SubElement(variables, "var", id="fM").text = "0"
        ET.SubElement(variables, "var", id="fC").text = "0"
        ET.SubElement(variables, "var", id="fB").text = "0"

        ET.SubElement(variables, "var", id="M", type="int extensional").text = "0 1 2 3 4 5"
        ET.SubElement(variables, "var", id="C", type="int extensional").text = "0 1 2 3 4 5"
        ET.SubElement(variables, "var", id="B", type="int extensional").text = "0 1"

    # 🟡 Seaux
    elif problem_type == "seaux":
        ET.SubElement(variables, "var", id="iG").text = "0"
        ET.SubElement(variables, "var", id="iP").text = "0"

        ET.SubElement(variables, "var", id="fG").text = "4"
        ET.SubElement(variables, "var", id="fP").text = "0"

        ET.SubElement(variables, "var", id="G", type="int extensional").text = "0 1 2 3 4 5"
        ET.SubElement(variables, "var", id="P", type="int extensional").text = "0 1 2 3"

    # 🟢 Loup / Chèvre / Salade
    elif problem_type == "loup":
        ET.SubElement(variables, "var", id="iL").text = "1"
        ET.SubElement(variables, "var", id="iC").text = "1"
        ET.SubElement(variables, "var", id="iS").text = "1"
        ET.SubElement(variables, "var", id="iB").text = "1"

        ET.SubElement(variables, "var", id="fL").text = "0"
        ET.SubElement(variables, "var", id="fC").text = "0"
        ET.SubElement(variables, "var", id="fS").text = "0"
        ET.SubElement(variables, "var", id="fB").text = "0"

        ET.SubElement(variables, "var", id="L", type="int extensional").text = "0 1"
        ET.SubElement(variables, "var", id="C", type="int extensional").text = "0 1"
        ET.SubElement(variables, "var", id="S", type="int extensional").text = "0 1"
        ET.SubElement(variables, "var", id="B", type="int extensional").text = "0 1"

    # -----------------------------
    # 📚 Vararrays
    # -----------------------------
    arrays = ET.SubElement(root, "variables")

    if problem_type == "missionnaires":
        ET.SubElement(arrays, "vararray", id="state").text = "M C B"
        ET.SubElement(arrays, "vararray", id="initial").text = "iM iC iB"
        ET.SubElement(arrays, "vararray", id="final").text = "fM fC fB"

    elif problem_type == "seaux":
        ET.SubElement(arrays, "vararray", id="state").text = "G P"
        ET.SubElement(arrays, "vararray", id="initial").text = "iG iP"
        ET.SubElement(arrays, "vararray", id="final").text = "fG fP"

    elif problem_type == "loup":
        ET.SubElement(arrays, "vararray", id="state").text = "L C S B"
        ET.SubElement(arrays, "vararray", id="initial").text = "iL iC iS iB"
        ET.SubElement(arrays, "vararray", id="final").text = "fL fC fS fB"

    # -----------------------------
    # 💾 Sauvegarde
    # -----------------------------
    tree = ET.ElementTree(root)
    tree.write(output_xml, encoding="utf-8", xml_declaration=True)

    print("✅ DOT → XML TALOS PARFAIT")
    print(f"📊 transitions : {len(transitions)}")
    print(f"📁 fichier : {output_xml}")


# -----------------------------
# ▶️ MAIN
# -----------------------------
if __name__ == "__main__":

    if len(sys.argv) != 2:
        print("Usage: python dot_to_xml.py fichier.gv")
        sys.exit(1)

    dot_file = sys.argv[1]
    output_xml = dot_file.replace(".gv", "_talos.xml")

    dot_to_xml(dot_file, output_xml)