# Multi-Agent KQML/KIF Communication

*A Python exercise demonstrating KQML and KIF communication between autonomous agents.*

<p align="center">
  <a href="https://github.com/John-JonSteyn/MultiAgentKQMLKIFCommunication/stargazers" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/github/stars/John-JonSteyn/MultiAgentKQMLKIFCommunication?style=for-the-badge&color=FF6058" alt="GitHub stars" /></a>
  <a href="https://github.com/John-JonSteyn/MultiAgentKQMLKIFCommunication" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/github/repo-size/John-JonSteyn/MultiAgentKQMLKIFCommunication?style=for-the-badge&color=FF6058" alt="Repository size" /></a>
  <a href="https://github.com/John-JonSteyn/MultiAgentKQMLKIFCommunication/commits/main" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/github/last-commit/John-JonSteyn/MultiAgentKQMLKIFCommunication?style=for-the-badge&color=FF6058" alt="Last commit" /></a>
  <a href="https://github.com/John-JonSteyn/MultiAgentKQMLKIFCommunication/blob/main/LICENSE" target="_blank" rel="noopener noreferrer"><img src="https://img.shields.io/github/license/John-JonSteyn/MultiAgentKQMLKIFCommunication?style=for-the-badge&color=FF6058" alt="License" /></a>
</p>

---

## Overview

This repository contains a Python exercise in the domain of multi-agent systems, focused on communication between autonomous agents. Alice is a procurement agent, Bob controls warehouse stock records, and Alice asks Bob about the availability and HDMI specification of 50-inch televisions.

KQML supplies the message envelope and communicative intent. The `ask-one` performative requests one answer, while `tell` communicates the requested fact. KIF supplies the propositional content carried by each message. This separation reflects KQML's design as a message format and protocol whose performatives express speech acts independently of the content language (Finin et al., 1994).

The model uses an illustrative warehouse state of 24 available 50-inch televisions with three HDMI slots per television.

---

## Exercise Scope

The exercise includes:

* represents KIF propositions as structured predicate-and-argument expressions;
* serialises complete `ask-one`, `tell`, and `error` KQML messages;
* correlates each response with its request through `:reply-with` and `:in-reply-to`;
* requires both agents to use the `warehouse-inventory` ontology;
* validates sender, receiver, content language, ontology and content arity;
* returns an explicit error rather than inventing facts for an unknown product;
* writes a plain-text transcript and structured JSON record; and
* uses only the Python standard library.

The exercise defines two agents:

| Agent | Role | Responsibility |
|---|---|---|
| Alice | Procurement agent | Requests the available quantity and product specifications required for purchasing. |
| Bob | Warehouse agent | Reads the controlled inventory state and returns supported warehouse facts. |

---

## Results

### Available stock

```text
(ask-one
  :sender Alice
  :receiver Bob
  :reply-with stock-query-001
  :language KIF
  :ontology warehouse-inventory
  :content (available-stock television-50-inch ?quantity))

(tell
  :sender Bob
  :receiver Alice
  :in-reply-to stock-query-001
  :language KIF
  :ontology warehouse-inventory
  :content (available-stock television-50-inch 24))
```

### HDMI slots

```text
(ask-one
  :sender Alice
  :receiver Bob
  :reply-with hdmi-query-001
  :language KIF
  :ontology warehouse-inventory
  :content (hdmi-slot-count television-50-inch ?slot-count))

(tell
  :sender Bob
  :receiver Alice
  :in-reply-to hdmi-query-001
  :language KIF
  :ontology warehouse-inventory
  :content (hdmi-slot-count television-50-inch 3))
```

---

## Output

![Rendered KQML and KIF dialogue transcript](Output/MultiAgentKQMLKIFDialogue.png)

*Figure 1. Rendered example of the generated four-message KQML transcript, showing two correlated query-response exchanges containing KIF propositions.*

The PNG is a static presentation of the generated transcript for display in this README. Runtime execution produces the following text and structured-data artefacts:

* `MultiAgentKQMLKIFDialogue.txt` - readable KQML transcript;
* `MultiAgentKQMLKIFDialogue.json` - structured message record.

---

## Repository Structure

```text
Source/
|- run_dialogue.py
`- multi_agent_kqml_kif_communication/
   |- __init__.py
   |- dialogue.py
   `- output_generation.py
Tests/
`- test_dialogue.py
Output/
|- MultiAgentKQMLKIFDialogue.json
|- MultiAgentKQMLKIFDialogue.png
`- MultiAgentKQMLKIFDialogue.txt
LICENSE
README.md
```

---

## How to Run

Python 3.10 or later is required. The implementation uses only the Python standard library.

Clone the repository and execute the dialogue:

```powershell
git clone https://github.com/John-JonSteyn/MultiAgentKQMLKIFCommunication.git
cd MultiAgentKQMLKIFCommunication
python Source\run_dialogue.py
```

To use another output directory:

```powershell
python Source\run_dialogue.py --output-directory "C:\path\to\outputs"
```

Run the validation suite with:

```powershell
python -m unittest discover -s Tests -p "test_*.py"
```

---

## References

Finin, T., Fritzson, R., McKay, D. and McEntire, R. (1994) 'KQML as an agent communication language', in *Proceedings of the Third International Conference on Information and Knowledge Management*, pp. 456-463. doi: [10.1145/191246.191322](https://doi.org/10.1145/191246.191322).

---

## License

This project is released under the MIT License. See the `LICENSE` file for details.
