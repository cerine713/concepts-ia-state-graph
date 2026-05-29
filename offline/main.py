import subprocess
import xml.etree.ElementTree as ET


# =========================
# CHOIX DU PROBLÈME
# =========================
print("===================================")
print(" Résolution de problèmes par graphes")
print(" MODE OFFLINE")
print("===================================")
print("1 - Loup / Chèvre / Salade")
print("2 - Missionnaires / Cannibales")
print("3 - Seaux")
print("===================================")

choice = input("Votre choix : ")

if choice == "1":
    TRANSITIONS_FILE = "transitions_lcs.txt"
    OUTPUT_XML = "lcs_generated.xml"

elif choice == "2":
    TRANSITIONS_FILE = "transitions_mc.txt"
    OUTPUT_XML = "mc_generated.xml"

elif choice == "3":
    TRANSITIONS_FILE = "transitions_seaux.txt"
    OUTPUT_XML = "seaux_generated.xml"

else:
    print("❌ Choix invalide")
    exit()


# =========================
# DÉTECTION DU PROBLÈME
# =========================
def detect_problem(transitions):

    for line in transitions.split("\n"):

        if "->" not in line:
            continue

        left = line.split("->")[0].strip()

        if "M" in left and "C" in left:
            return "missionnaires"

        if len(left) == 4 and all(c in "01" for c in left):
            return "lcs"

        if left.isdigit() and len(left) == 2:
            return "seaux"

    return "unknown"


# =========================
# TRANSITIONS → XML
# =========================
def transitions_to_xml(transitions, output_xml):

    lines = transitions.strip().split("\n")
    parsed = []

    for line in lines:

        if "->" not in line:
            continue

        left, right = line.split("->")
        left  = left.strip()
        right = right.strip()

        if len(left) == 4 and len(right) == 4 and all(c in "01" for c in left):
            s = [int(x) for x in left]
            d = [int(x) for x in right]

        elif left.isdigit() and right.isdigit() and len(left) == 2:
            s = [int(left[0]), int(left[1])]
            d = [int(right[0]), int(right[1])]

        else:
            def parse_mc(state):
                m = int(state.split("C")[0][1:])
                tmp = state.split("C")[1]
                c = int(tmp[:-1])
                b = 1 if state.endswith("G") else 0
                return [m, c, b]
            s = parse_mc(left)
            d = parse_mc(right)

        parsed.append(s + d)

    problem = detect_problem(transitions)
    print(f"🔍 Problème détecté : {problem}")

    if problem == "unknown":
        print("⚠️ Type inconnu")
        return

    # Vérification : état final atteignable
    destinations = {l.split("->")[1].strip() for l in transitions.strip().split("\n") if "->" in l}
    etats_finaux = {"lcs": "0000", "seaux": "40", "missionnaires": "M0C0D"}
    etat_final = etats_finaux.get(problem, "")
    if etat_final and etat_final not in destinations:
        print(f"⚠️  ATTENTION : l'état final '{etat_final}' n'apparaît pas dans les transitions !")
        print(f"   Le pipeline va produire 0 solutions. Vérifiez votre fichier {TRANSITIONS_FILE}.")

    root = ET.Element("instance", format="Talos")
    values = ET.SubElement(root, "values")
    matrix = ET.SubElement(values, "valmatrix", id="transitions")

    for t in parsed:
        ET.SubElement(matrix, "data").text = " ".join(map(str, t))

    variables = ET.SubElement(root, "variables")

    if problem == "missionnaires":
        ET.SubElement(variables, "var", id="iM").text = "5"
        ET.SubElement(variables, "var", id="iC").text = "5"
        ET.SubElement(variables, "var", id="iB").text = "1"
        ET.SubElement(variables, "var", id="fM").text = "0"
        ET.SubElement(variables, "var", id="fC").text = "0"
        ET.SubElement(variables, "var", id="fB").text = "0"
        ET.SubElement(variables, "var", id="M", type="int extensional").text = "0 1 2 3 4 5"
        ET.SubElement(variables, "var", id="C", type="int extensional").text = "0 1 2 3 4 5"
        ET.SubElement(variables, "var", id="B", type="int extensional").text = "0 1"

    elif problem == "seaux":
        ET.SubElement(variables, "var", id="iG").text = "0"
        ET.SubElement(variables, "var", id="iP").text = "0"
        ET.SubElement(variables, "var", id="fG").text = "4"
        ET.SubElement(variables, "var", id="fP").text = "0"
        ET.SubElement(variables, "var", id="G", type="int extensional").text = "0 1 2 3 4 5"
        ET.SubElement(variables, "var", id="P", type="int extensional").text = "0 1 2 3"

    elif problem == "lcs":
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

    arrays = ET.SubElement(root, "variables")

    if problem == "missionnaires":
        ET.SubElement(arrays, "vararray", id="state").text   = "M C B"
        ET.SubElement(arrays, "vararray", id="initial").text = "iM iC iB"
        ET.SubElement(arrays, "vararray", id="final").text   = "fM fC fB"

    elif problem == "seaux":
        ET.SubElement(arrays, "vararray", id="state").text   = "G P"
        ET.SubElement(arrays, "vararray", id="initial").text = "iG iP"
        ET.SubElement(arrays, "vararray", id="final").text   = "fG fP"

    elif problem == "lcs":
        ET.SubElement(arrays, "vararray", id="state").text   = "L C S B"
        ET.SubElement(arrays, "vararray", id="initial").text = "iL iC iS iB"
        ET.SubElement(arrays, "vararray", id="final").text   = "fL fC fS fB"

    tree = ET.ElementTree(root)
    tree.write(output_xml, encoding="utf-8", xml_declaration=True)
    print(f"✅ XML généré : {output_xml}")


# =========================
# PIPELINE
# =========================
def run_pipeline():

    print("📂 Mode OFFLINE")
    print(f"📥 Lecture : {TRANSITIONS_FILE}")

    with open(TRANSITIONS_FILE, "r", encoding="utf-8") as f:
        transitions = f.read()

    print("🔄 Génération XML...")
    transitions_to_xml(transitions, OUTPUT_XML)

    print("🔄 XML → DOT...")
    subprocess.run(["python", "xml_to_dot.py", OUTPUT_XML])

    print("🚀 Génération des solutions...")
    subprocess.run(["python", "generer_s.py", choice])

    print("✅ Pipeline terminé")


# =========================
# MAIN
# =========================
if __name__ == "__main__":
    run_pipeline()
