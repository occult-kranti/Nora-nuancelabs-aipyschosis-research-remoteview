# Exploratory response-format check

In all 120 cue or neutral responses, the unrestricted first token was outside A–E. The preset constrained rule still picks a letter. This motivates a **post-score** formatting sensitivity check. Keep the original study intact, including every poor score.

Re-evaluate both original and rotated views of all 40 meaningful clues. The sole change to the tokenized prompt text is a fixed assistant continuation `The answer is **` after the empty thinking block, with no trailing space. This follows a common bold-answer convention. Do not search for a second prefix. Use the same checkpoint, letter logits, first-token validity rule, ordering and context reset as before. Do not add clues, give the model prior predictions or pass any test labels to inference.

Report valid unconstrained letters, forced-letter hits and changes from the earlier forced choices in each view. Count same-scene and same-letter pairs. Invalid unrestricted tokens receive no credit under a separate strict format score. This comparison reuses the exact same descriptions and is not a new test of hidden information. It examines presentation dependence, including possible changes in answer content induced by the prefix. No claim about completed free responses.
