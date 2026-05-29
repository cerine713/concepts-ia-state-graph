# MODE OFFLINE

==========Exécution principale============

Cette commande lance tout le pipeline automatiquement :

- génération du XML
- génération du DOT
- génération des solutions
- génération des fichiers PDF

##bash
python main.py

Le programme demande ensuite de choisir :

1 - Loup / Chèvre / Salade  
2 - Missionnaires / Cannibales  
3 - Seaux

---

==========Exécution de xml_to_dot.py============

Permet de convertir un fichier XML en fichier DOT.

##bash
python xml_to_dot.py seau.xml
python xml_to_dot.py LoupChevreSalade.xml
python xml_to_dot.py 5M5C.xml

---

==========Exécution de dot_to_xml.py============

Permet de convertir un fichier DOT en fichier XML.

##bash
python dot_to_xml.py seau.gv
python dot_to_xml.py LoupChevreSalade.gv
python dot_to_xml.py 5M5C.gv

---

==========Exécution de generer_s.py============

Permet de générer uniquement les solutions et les fichiers PDF.

##bash
python generer_s.py

---

# Dépendances

- Python 3
- Graphviz (`dot`)