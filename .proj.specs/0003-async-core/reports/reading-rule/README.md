# Two rules for reading a reply, compared 2026-12-31

`compare.py` judges the saved replies of `../prompt-trial/replies/` and ten made-up replies in which a model repeats an object from a page (*run*, `results.txt`). It was run from the folder that held `trial.py`; its paths are those of that folder.

- `mine`: the object at the start counts, whatever follows. The first draft of the spec.
- `N`: behind the object only white space, a closing fence and the model's end marker. Proposed by the coordinating session.
- `N_plus_brackets`: N, and stray `}` and `]`. **In the spec since round 1.**

With the chosen wording, of 20: Qwen 16 with 0.7.3's parser, 19 `mine`, 16 `N`, 18 `N_plus_brackets`; Gemma 0, 11, 11, 11. Of the shapes 1 to 9, `mine` turns 3, 4, 6, 7, 8 and 9 into calls that 0.7.3 refused, both forms of N only 6 and 7. Shape 5 is a call in all of them.
Whole runs with thinking on have not been measured with any of the three.
