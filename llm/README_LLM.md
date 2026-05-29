\# MODE LLM



==========Exécution principale============



Cette commande lance tout le pipeline automatiquement :



\- lecture des transitions générées par le LLM

\- génération du XML

\- génération du DOT

\- génération des solutions

\- génération des fichiers PDF



\##bash

python main\_llm.py



Le programme demande ensuite de choisir :



1 - Loup / Chèvre / Salade  

2 - Missionnaires / Cannibales  

3 - Seaux



\---



==========Utilisation des prompts============



Les prompts à utiliser sont :



\- prompt\_lcs.txt

\- prompt\_mc.txt

\- prompt\_seaux.txt



Le contenu du prompt doit être copié dans ChatGPT.



Les transitions générées doivent ensuite être copiées dans :



\- transitions\_lcs\_llm.txt

\- transitions\_mc\_llm.txt

\- transitions\_seaux\_llm.txt



\---



==========Exécution de xml\_to\_dot.py============



Permet de convertir un fichier XML en fichier DOT.



\##bash

python xml\_to\_dot.py seaux\_generated.xml

python xml\_to\_dot.py lcs\_generated.xml

python xml\_to\_dot.py mc\_generated.xml



\---



==========Exécution de dot\_to\_xml.py============



Permet de convertir un fichier DOT en fichier XML.



\##bash

python dot\_to\_xml.py seaux\_generated.gv

python dot\_to\_xml.py lcs\_generated.gv

python dot\_to\_xml.py mc\_generated.gv



\---



==========Exécution de generate\_s.py============



Permet de générer uniquement les solutions et les fichiers PDF.



\##bash

python generate\_s.py



\---



\# Dépendances



\- Python 3

\- Graphviz (`dot`)

