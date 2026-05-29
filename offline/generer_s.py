#!/usr/bin/env python3
"""
Génération des graphes de solutions pour les problèmes de planification.

Pour chaque problème (fichier .gv + .xml associé), ce script :
  1. Parse le graphe complet depuis le .gv
  2. Trouve tous les chemins (solutions) de l'état initial à l'état final
  3. Génère un fichier .gv par solution : arcs normaux en noir, arcs de la solution en rouge
  4. Convertit chaque .gv en PDF via Graphviz (dot)

Usage :
    python3 generate_solutions.py

Dépendances :
    - graphviz (binaire `dot`) installé sur le système
    - Python 3.7+
"""

import re
import os
import subprocess
import sys
from collections import defaultdict


# ==============================================================================
# Parsing du fichier .gv
# ==============================================================================

def parse_gv(filepath: str):

    content = open(filepath, encoding="utf-8").read()

    edges = re.findall(
        r'(\w+)\s*->\s*(\w+)\s*\[label\s*=\s*"([^"]+)"\]',
        content
    )

    initial_matches = re.findall(
        r'(\w+)\s*\[.*?fillcolor\s*=\s*green',
        content
    )

    final_matches = re.findall(
        r'(\w+)\s*\[.*?fillcolor\s*=\s*blue',
        content
    )

    if not initial_matches:
        raise ValueError(
            f"Aucun nœud initial trouvé dans {filepath}"
        )

    if not final_matches:
        raise ValueError(
            f"Aucun nœud final trouvé dans {filepath}"
        )

    initial = initial_matches[0]
    final = final_matches[0]

    node_labels = {}

    for line in content.splitlines():

        if '->' in line:
            continue

        m = re.search(
            r'(\w+)\s*\[.*?label\s*=\s*"((?:[^"\\]|\\.)*)"',
            line
        )

        if m:

            nid = m.group(1)
            lbl = m.group(2)

            if nid not in node_labels:
                node_labels[nid] = lbl

    rankdir_match = re.search(
        r'rankdir\s*=\s*(\w+)',
        content
    )

    rankdir = rankdir_match.group(1) if rankdir_match else None

    DOT_KEYWORDS = {
        'graph',
        'digraph',
        'node',
        'edge',
        'subgraph',
        'strict'
    }

    node_order = []

    for line in content.splitlines():

        if '->' in line:
            continue

        m = re.search(r'(\w+)\s*\[', line)

        if m:

            nid = m.group(1)

            if nid not in node_order and nid not in DOT_KEYWORDS:
                node_order.append(nid)

    return (
        edges,
        initial,
        final,
        node_labels,
        rankdir,
        node_order,
        content
    )


# ==============================================================================
# Recherche de tous les chemins
# ==============================================================================

def find_all_paths(edges, start: str, end: str,
                   exact_length: int = None,
                   final_loop: bool = False):

    adj = defaultdict(list)

    for src, dst, lbl in edges:
        adj[src].append((dst, lbl))

    if exact_length is not None:

        # -------------------------------------------------------
        # Mode longueur exacte : le nombre d'arcs est imposé.
        # Les revisites de nœuds sont autorisées.
        # Si final_loop=True, l'état final peut boucler sur
        # lui-même pour remplir les arcs restants.
        # -------------------------------------------------------
        def dfs_fixed(cur, depth, path_nodes, path_edges):

            if depth == exact_length:
                if cur == end:
                    yield list(path_nodes), list(path_edges)
                return

            for nxt, lbl in adj[cur]:
                path_nodes.append(nxt)
                path_edges.append((cur, nxt, lbl))
                yield from dfs_fixed(nxt, depth + 1, path_nodes, path_edges)
                path_edges.pop()
                path_nodes.pop()

            # Boucle implicite sur l'état final
            if final_loop and cur == end:
                path_nodes.append(end)
                path_edges.append((end, end, 'stay'))
                yield from dfs_fixed(end, depth + 1, path_nodes, path_edges)
                path_edges.pop()
                path_nodes.pop()

        yield from dfs_fixed(start, 0, [start], [])

    else:

        # -------------------------------------------------------
        # Mode chemins simples : sans répétition de nœud,
        # longueur libre.
        # -------------------------------------------------------
        def dfs_simple(cur, visited, path_nodes, path_edges):

            if cur == end:
                yield list(path_nodes), list(path_edges)
                return

            for nxt, lbl in adj[cur]:

                if nxt in visited:
                    continue

                visited.add(nxt)
                path_nodes.append(nxt)
                path_edges.append((cur, nxt, lbl))

                yield from dfs_simple(nxt, visited, path_nodes, path_edges)

                path_edges.pop()
                path_nodes.pop()
                visited.remove(nxt)

        yield from dfs_simple(start, {start}, [start], [])


# ==============================================================================
# Génération DOT des solutions
# ==============================================================================

def build_gv(problem_name: str,
             sol_idx: int,
             all_edges,
             sol_edges,
             node_labels: dict,
             initial: str,
             final: str,
             rankdir: str = None,
             node_order: list = None,
             original_content: str = None,
             sol_nodes: set = None):

    sol_set = {(s, d) for s, d, _ in sol_edges}

    if sol_nodes is None:
        sol_nodes = {
            n
            for s, d, _ in sol_edges
            for n in (s, d)
        }

    lines = [f'digraph {problem_name}_sol{sol_idx} {{']

    lines.append('    graph [fontsize=12, splines=true, overlap=false]')

    if rankdir:
        lines.append(f'    rankdir={rankdir};')

    lines.append('    node [shape=circle, fontsize=9]')
    lines.append('    edge [fontsize=9, arrowsize=0.8]')
    lines.append('')

    for src, dst, lbl in all_edges:

        if (src, dst) in sol_set:

            lines.append(
                f'    {src} -> {dst} '
                f'[label="{lbl}", color=red, penwidth=2.5]'
            )

        else:

            lines.append(
                f'    {src} -> {dst} '
                f'[label="{lbl}", color=black]'
            )

    lines.append('')

    all_nodes_set = (
        {src for src, _, _ in all_edges}
        |
        {dst for _, dst, _ in all_edges}
    )

    ordered_nodes = (
        [n for n in node_order if n in all_nodes_set]
        if node_order
        else sorted(all_nodes_set)
    )

    for node in ordered_nodes:

        lbl = node_labels.get(node, node).replace('\n', '\\n')

        in_sol = node in sol_nodes

        if node == initial:

            if in_sol:

                lines.append(
                    f'    {node} '
                    f'[label="{lbl}", '
                    f'style="filled,bold", '
                    f'fillcolor=green, '
                    f'fontcolor=white, '
                    f'penwidth=3]'
                )

            else:

                lines.append(
                    f'    {node} '
                    f'[label="{lbl}", '
                    f'style=filled, '
                    f'fillcolor=green, '
                    f'fontcolor=white]'
                )

        elif node == final:

            if in_sol:

                lines.append(
                    f'    {node} '
                    f'[label="{lbl}", '
                    f'style="filled,bold", '
                    f'fillcolor=blue, '
                    f'fontcolor=white, '
                    f'penwidth=3]'
                )

            else:

                lines.append(
                    f'    {node} '
                    f'[label="{lbl}", '
                    f'style=filled, '
                    f'fillcolor=blue, '
                    f'fontcolor=white]'
                )

        else:

            if in_sol:

                lines.append(
                    f'    {node} '
                    f'[label="{lbl}", '
                    f'style=bold, '
                    f'penwidth=3]'
                )

            else:

                lines.append(
                    f'    {node} '
                    f'[label="{lbl}"]'
                )

    lines.append('}')

    return '\n'.join(lines)


# ==============================================================================
# Conversion DOT -> PDF
# ==============================================================================

def dot_to_pdf(gv_path: str, pdf_path: str):

    dot_candidates = ['dot']

    if os.name == 'nt':

        dot_candidates += [
            r'C:\Program Files\Graphviz\bin\dot.exe',
            r'C:\Program Files (x86)\Graphviz\bin\dot.exe',
        ]

    dot_cmd = None

    for candidate in dot_candidates:

        try:

            subprocess.run(
                [candidate, '-V'],
                capture_output=True
            )

            dot_cmd = candidate
            break

        except FileNotFoundError:
            continue

    if dot_cmd is None:

        print("Graphviz introuvable")
        return

    subprocess.run(
        [dot_cmd, '-Tpdf', gv_path, '-o', pdf_path],
        capture_output=True,
        text=True
    )


# ==============================================================================
# Traitement
# ==============================================================================

def process_problem(gv_path: str,
                    output_dir: str,
                    max_solutions: int = None,
                    problem_name_override: str = None,
                    exact_length: int = None,
                    final_loop: bool = False):

    problem_name = (
        problem_name_override
        if problem_name_override
        else os.path.splitext(
            os.path.basename(gv_path)
        )[0]
    )

    print(f"\n{'='*60}")
    print(f"Problème : {problem_name}")
    print(f"{'='*60}")

    (
        edges,
        initial,
        final,
        node_labels,
        rankdir,
        node_order,
        original_content
    ) = parse_gv(gv_path)

    print(f"  Nœud initial : {initial}")
    print(f"  Nœud final   : {final}")
    print(f"  Nombre d'arcs : {len(edges)}")

    solutions = list(find_all_paths(
        edges,
        initial,
        final,
        exact_length=exact_length,
        final_loop=final_loop
    ))

    print(f"  Nombre de solutions : {len(solutions)}")

    if max_solutions is not None:
        solutions = solutions[:max_solutions]

    os.makedirs(output_dir, exist_ok=True)

    for i, (path_nodes, sol_edges) in enumerate(solutions, 1):

        path_str = " -> ".join(path_nodes)

        print(f"  Solution {i:>3} : {path_str}")

        gv_content = build_gv(
            problem_name,
            i,
            edges,
            sol_edges,
            node_labels,
            initial,
            final,
            rankdir,
            node_order,
            original_content=original_content,
            sol_nodes=set(path_nodes)
        )

        gv_out = os.path.join(
            output_dir,
            f"{problem_name}_sol{i:03d}.gv"
        )

        with open(gv_out, 'w', encoding='utf-8') as f:
            f.write(gv_content)

        pdf_out = os.path.join(
            output_dir,
            f"{problem_name}_sol{i:03d}.pdf"
        )

        dot_to_pdf(gv_out, pdf_out)

    print(f"  Fichiers générés dans : {output_dir}")

    return len(solutions)


# ==============================================================================
# MAIN
# ==============================================================================

if __name__ == "__main__":

    INPUT_DIR = "."
    OUTPUT_DIR = "./solutions"
    MAX_SOLUTIONS = None

    if len(sys.argv) > 1:

        choice = sys.argv[1]

        if choice == "1":

            GV_FILES = [
                ("lcs_generated.gv",
                 "LoupChevreSalade",
                 9,
                 True)
            ]

        elif choice == "2":

            GV_FILES = [
                ("mc_generated.gv",
                 "MC",
                 11,
                 False)
            ]

        elif choice == "3":

            GV_FILES = [
                ("seaux_generated.gv",
                 "seau",
                 9,
                 False)
            ]

        else:

            print("❌ Choix invalide")
            sys.exit(1)

    else:

        GV_FILES = [
            ("LoupChevreSalade.gv",
             "LoupChevreSalade",
             9,
             True),

            ("seau.gv",
             "seau",
             9,
             False),

            ("5M5C.gv",
             "MC",
             11,
             False),
        ]

    entries = []

    for entry in GV_FILES:

        fname, pname, elen, floop = entry

        entries.append(
            (
                os.path.join(INPUT_DIR, fname),
                pname,
                elen,
                floop
            )
        )

    total = 0

    for gv_file, problem_name_override, exact_length, final_loop in entries:

        if not os.path.isfile(gv_file):

            print(f"[ERREUR] Fichier introuvable : {gv_file}")
            continue

        n = process_problem(
            gv_file,
            OUTPUT_DIR,
            MAX_SOLUTIONS,
            problem_name_override=problem_name_override,
            exact_length=exact_length,
            final_loop=final_loop
        )

        total += n

    print(f"\n{'='*60}")
    print(
        f"Total : {total} solution(s) générée(s) "
        f"dans '{OUTPUT_DIR}/'"
    )
    print(f"{'='*60}")