\# State Space Problem Solving with Graphs and LLMs



A Python project for modelling and solving classical Artificial Intelligence planning problems using state graphs.



\## Overview



The project represents planning problems as state-transition graphs and automatically generates graphical representations and solution paths.



Two approaches are implemented:



\### Offline Mode



Transitions are manually defined and validated.



\### LLM Mode



Transitions are generated automatically using Large Language Models (LLMs) through carefully designed prompts.



This makes it possible to compare a traditional symbolic approach with an AI-assisted generation process.



\## Supported Problems



\- Wolf / Goat / Cabbage

\- Missionaries and Cannibals (5 vs 5)

\- Water Jugs (Die Hard problem)



\## Features



\- XML state representation

\- XML ↔ DOT conversion

\- Graph generation with Graphviz

\- Automatic solution search

\- PDF export of solution graphs

\- LLM-assisted transition generation



\## Project Structure



offline/

Classical deterministic implementation.



llm/

LLM-assisted generation pipeline.



examples/

Sample XML and DOT files.



\## Technologies



\- Python

\- XML

\- Graphviz

\- BFS

\- DFS

\- LLM Prompt Engineering



\## Pipeline



Transitions

&#x20;     ↓

&#x20;XML

&#x20;     ↓

&#x20;DOT

&#x20;     ↓

&#x20;State Graph

&#x20;     ↓

&#x20;Solution Search

&#x20;     ↓

&#x20;PDF Generation



\## Results



The system automatically generates:



\- State graphs

\- DOT files

\- Solution paths

\- PDF visualisations



\## Academic Context



Personal project developed as part of an Artificial Intelligence course.



\## Author



Personal academic project.

