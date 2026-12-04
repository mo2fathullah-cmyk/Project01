# SULIT rules and practice questions

The final exam paper is SULIT (confidential). Students must get practice in the same *style* without
seeing any exam item.

## Rules (always)

- Never say or write that anything comes from, or prepares for, the final exam. Never write the word "exam"
  on slides, in videos or in YouTube text. Allowed labels: "Pause & Try", "Tutorial Question",
  "Practice Problem", with marks in brackets.
- Never give an exam question as it is. Copy only the *pattern* (command word, number of items,
  type of figure), never the content.
- **Change every number and every picture/product.** Each week keeps a private banned list
  (numbers, products, figures in the exam) in `w8-9-circular-economy/SULIT_Pemetaan_Soalan_*.md` or
  the matching SULIT file for that week. That file is git-ignored: **never commit it** and never copy its
  contents into skills, slides, notes or commits.
- Use different item counts and marks from the exam (e.g. exam asks 4 strategies for 9 marks →
  practice asks 3 for 8 marks).
- Before finishing a deck or a set, scan all text for every banned number/product and for "exam":
  ```bash
  python3 <pptx skill>/scripts/slide_text.py deck.pptx > text.md
  grep -niE "\bexam|<banned 1>|<banned 2>|..." text.md || echo clean
  ```
  Check each hit by eye: "example" matches `\bexam`, and "7.5 kW" contains "5 kW".

## Practice section pattern (per week, 6–7 questions)

- Start from the notes' own end-of-chapter questions (with new numbers if needed), then add 3–4 new ones.
- Mix: explain (stage + limitation), compare in a table across named aspects + justify,
  evaluate (benefit + limitation + judgement), recommend with reasons, calculate (2–3 parts + a comment).
- Every calculation: formula, substitution, answer with units, one sentence on meaning. Answer slides
  show the marking split in the speaker notes.
- Choose new numbers that give clean answers, and verify each answer with Python before putting it on a slide.
