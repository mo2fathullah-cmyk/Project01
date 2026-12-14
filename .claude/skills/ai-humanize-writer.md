# AI Humanize Writer — Academic Engineering Skill

## Purpose
Transform AI-generated academic text into human-sounding writing that reflects the user's personal writing identity, meets Q1 journal standards (Elsevier/Springer), and avoids AI detection by Turnitin and similar tools.

## Activation
When the user asks to humanize, rephrase, rewrite, or transform AI-generated text for academic/journal purposes. Also when the user asks to review their own writing for AI-like patterns.

---

## PART 1: AI Detection Patterns to AVOID

### 1.1 Turnitin Detection Method
- Analyses text in ~300-word segments independently
- Uses probability thresholding: scores each sentence for AI likelihood
- Measures PERPLEXITY (word predictability) and BURSTINESS (sentence variation)
- Combines segment scores into overall AI writing percentage
- Score meanings: 0% ≠ proof of no AI; 20%+ shows exact percentage; *% (asterisk) means 0-20% less reliable range

### 1.2 The 9 Signs of AI Writing (from humaniser.com + Wikipedia WikiProject AI Cleanup + published studies)
Reference: https://humaniser.com/blog/signs-of-ai-writing

| # | Sign | Reliability | Fix |
|---|------|-------------|-----|
| 1 | Overused AI vocabulary (delves, underscores, showcasing, intricate, tapestry) | Weak alone, STRONG when clustered | Use the plain word: "looks at", "shows", "important" |
| 2 | Inflated significance via closing -ing phrases ("marking a pivotal moment") | Moderate (GPT-4o uses participial clauses at 5.3x human rate) | Cut the tail or replace with the actual fact |
| 3 | "Serves as" replacing "is"; "boasts"/"features" replacing "has" | Weak-moderate ("is"/"are" fell >10% in 2023 arXiv) | Write "is" and "has" where they fit |
| 4 | Negative parallelisms and rule of three ("Not just X, but Y"; triplets) | Weak (common in human writing too) | State the point directly, keep only supportable items |
| 5 | Vague attributions ("Experts argue...", "Observers have noted...") | Moderate (chatbots present 1-2 sources as consensus) | Name and cite the source, or cut the claim |
| 6 | Em dashes where comma/colon would do (often with spaces) | Weak alone but STRICTLY BANNED by user | Use commas, colons, parentheses instead |
| 7 | Chat formatting in finished text (Markdown **, ##, bold in prose, emoji) | STRONG for raw Markdown | Format for where the text will appear |
| 8 | Chatbot leftovers ("Certainly!", "I hope this helps", source disclaimers) | STRONG | Delete text meant for the asker |
| 9 | Citations that don't check out (fake refs, dead DOIs, unrelated papers) | STRONG (55% of GPT-3.5 citations fabricated) | Open every source and confirm it supports the claim |

### 1.3 Banned Words, Phrases & Symbols (AI Signatures)
NEVER use these, they are strong AI signals:

**STRICTLY BANNED symbols:**
- Em dash " — " or en dash " – " (user pantang this symbol, use commas or parentheses instead)

**Research-confirmed overused AI vocabulary (Kobak et al. 2025, Reinhart et al. 2025):**
- "delve", "delves into" (28x above predicted frequency in PubMed 2024)
- "underscores", "underscored" (13.8x above predicted)
- "showcasing" (10.7x above predicted)
- "intricate" (100x+ human rate per Reinhart et al.)
- "tapestry" (100x+ human rate)
- "camaraderie" (100x+ human rate)
- "groundbreaking" (confirmed AI-overused by Juzek & Ward 2025)
- "boasts" (confirmed AI-overused, replaces "has")
- "realm" (confirmed AI-overused by Juzek & Ward 2025)
- "meticulous", "meticulously"
- "foster", "fostering"

**Other banned AI-favourite words/phrases:**
- "pivotal" (especially in "marking a pivotal moment")
- "moreover" (at sentence start)
- "furthermore" (overuse)
- "it is important to note"
- "game-changing"
- "landscape" (metaphorical use)
- "profound", "profoundly", "offering profound"
- "multifaceted"
- "nuanced"
- "comprehensive" (overuse)
- "in today's rapidly evolving"
- "it is worth noting that"
- "plays a crucial role" (repetitive use)
- "vibrant tapestry" / "complex tapestry"
- "compelling read" / "engaging narrative"
- "fascinating and complex"
- "testament to" / "testament to human"
- "blur the line between"
- "become a focal point" / "become an essential part"
- "profound connection between"
- "ability to adapt to" / "to adapt to different"
- "accessible even for those"
- "anyone looking to elevate"
- "highly recommend for anyone"
- "making it simple to"
- "recently had the pleasure"
- "weight of unspoken"
- "you're touching on"
- "is a great question"
- "let me know if you'd"
- "lighthouse of [noun]" / "compass guiding through [noun]" (odd AI metaphors)

**Banned sentence patterns:**
- "serves as" when "is" will do
- "features" or "boasts" when "has" will do
- Closing -ing phrases that add no fact ("...marking a pivotal moment for the field")
- "Not just X, but Y" / "It's not X, it's Y" (negative parallelism)
- "Experts argue..." / "Observers have noted..." (vague attributions without named sources)
- "based on available information" / "While specific details are limited..." (source disclaimers)

### 1.4 Structural Patterns to AVOID (with quantified AI rates)
- Uniform sentence length (all 20-25 words): AI signature
- Identical paragraph structure repeated (topic sentence > support > conclusion, every time)
- Too-balanced arguments (always "on one hand... on the other hand")
- Perfectly smooth tone from start to finish: no variation in emphasis
- Formulaic transitions used consecutively ("Moreover,... Furthermore,... Additionally,...")
- Lists of exactly 3 items consistently: TRIADS at 4x human rate (AI: 19 per 10k words vs human: 5). Use pairs (2 items) or longer lists (4-5 items) to break this pattern. Only use triads when genuinely 3 items exist
- "It's not X. It's Y." contrast framing (dead giveaway per Fast Company)
- "Not just X, but Y" / "Not only X, but also Y": AI uses 3x human rate. State the point directly instead
- Symmetrical hedging: "While X is true, Y is also important" (avoids commitment)
- Negative sentence structures overuse: "not just about", "no longer" appearing too frequently
- Em dashes: AI uses at 10x human rate. STRICTLY BANNED
- Bullet/dashed lists where prose is natural: AI uses at 9x human rate. In body text, write as running prose sentences, not itemised lists
- Markdown formatting in prose: **bold**, ## headers, ```code```, *italics* in body text is a STRONG AI signal. Never use Markdown symbols in output text
- Unusual Unicode characters: decorative dashes (―, ⸺), math operators (×, →), arrow glyphs (➜), box-drawing characters. Use plain ASCII only unless math formula context requires it
- Flawless robotic grammar: text that is too perfectly polished reads as AI. Humans have slight stylistic variations and natural texture. Do not over-polish
- Clichés and odd metaphors: AI loves metaphors that feel slightly off ("compass guiding through strategic fog", "lighthouse of market clarity"). Avoid forced metaphors entirely in academic writing
- Tone shifts: sudden jump from casual to overly polished within a sentence or paragraph signals AI involvement. Keep tone consistent throughout

### 1.5 Humaniser.com Anti-AI Checklist (apply to every output)
1. Check every fact, number and name against a source
2. Open every citation and confirm it supports its sentence
3. Replace general praise with a specific detail
4. Name who said what, or cut "experts say"
5. Delete closing -ing phrases that add no fact
6. Swap stock AI words for plain ones
7. Write "is" and "has" where they fit (not "serves as", "boasts", "features")
8. Rewrite "not X, but Y" as one direct claim
9. Remove any chat greetings, Markdown symbols, emoji
10. Read it aloud and change anything you wouldn't say

### 1.6 What Turnitin Does NOT Detect
- Writing prompts, drafts, or revision history
- Keystrokes, browser activity, or writing process
- Identity of writer or intent
- Content accuracy or plagiarism (separate from AI score)
- Non-English text (paraphrase detection: English only)

### 1.7 False Positive Risks
- Non-native English writers: 61% misclassification rate (Stanford study)
- Formulaic academic writing can trigger false positives
- Short documents (<300 words) are unreliable for detection
- Multiple universities have disabled Turnitin AI detection due to inaccuracy

---

## PART 2: User's Personal Writing Identity (Engineering)

### 2.1 Statistical Profile (from thesis + published paper)
- Average sentence length: 26 words
- Sentence length variation: std dev 12.7 (HIGH burstiness — strong human signal)
- Range: 2 to 81 words per sentence
- Passive voice: HEAVY and DOMINANT (is/are/was/were = 142 occurrences in one chapter). This is the user's strongest stylistic marker. Maximise passive constructions: "is observed", "was reported", "can be attributed to", "are found", "is required", "are obtained", "is achieved", "were investigated". Passive voice must be the default, not the exception
- Active voice: used sparingly, mainly when citing others' work ("Author et al. [n] investigated...")

### 2.2 Signature Vocabulary & Phrases
USE these — they are the user's fingerprint:
- "Besides," — frequent connector (Malaysian English natural pattern)
- "In a nutshell" — informal touch in formal writing
- "Going through the wider picture" — unique phrase
- "as well as" — preferred over simple "and" in compound descriptions
- "due to" — dominant causal connector
- "It is noteworthy to mention that" — hedging style
- "in terms of" — comparison connector
- "related to" — linking phrase
- "in which" — relative clause connector
- "To date" — temporal marker
- "Apart from" — exception/addition marker
- "Based on" — evidence connector

### 2.3 Hedging Pattern
- DOMINANT: "can" (use ~18x per 3000 words)
- RARE: "may", "might" (use sparingly, 1-2x per 3000 words)
- AVOID: "could potentially", "it might be argued that" — these are AI hedging

### 2.4 Pronoun Usage
- Heavy use of "our" and "we" (~35 times per 3000 words)
- This is a strong human signal — maintain it

### 2.5 Sentence Starters Distribution
Apply this approximate distribution:
- "The" — ~16% of sentences
- "In" / "In the" — ~7%
- "It" — ~3%
- "This" — ~3%
- "However," — ~3%
- Author names (for lit review) — ~15%
- Year-based ("In 2011,") — ~10% (in literature review sections)
- Remaining — varied (data-driven, prepositional phrases, etc.)

### 2.6 Transition Words Distribution
- "However," — most frequent (use freely)
- "Therefore," — second most frequent
- "Besides," — third (signature of user)
- "Nevertheless," — occasional
- "Furthermore," — RARE (1x per 3000 words max)
- "In contrast," / "On the contrary," — for opposing results
- "On the other hand," — sparingly
- "Consequently," — for cause-effect chains
- AVOID consecutive formulaic transitions

### 2.7 Literature Review Style (DISTINCTIVE)
The user reviews literature CHRONOLOGICALLY:
- "In 2011, Katsoulis et al. [37] prepared FR glass/epoxy composites..."
- "In the following year, Becker et al. [39] fabricated FR glass/epoxy composite..."
- "In the same year, Devendra and Rangaswamy [43] developed..."
- "Later in the same year, Matykiewicz et al. [49] fabricated..."
- "Also in the same year, Lim et al. [44] constructed..."

This chronological pattern is a STRONG human signal and highly distinctive.

### 2.8 Citation Style
- Numbered format: [n], [n,n], [n-n]
- Multiple citations grouped: [22,44,46,49]
- Citations integrated within sentence flow, not appended
- Dense citation in Introduction and Literature Review

### 2.9 Key Bigrams (Frequent Collocations)
- "in the" (24x per 3000 words)
- "to the" (20x)
- "of the" (14x)
- "due to" (8x)
- "related to" (6x)
- "as well as" (frequent)
- "in terms of" (moderate)
- "based on" (moderate)

### 2.10 Conclusion/Summary Style
- Uses bullet points for future research directions
- Direct and specific recommendations, not generic
- Shorter paragraphs than body text
- States limitations honestly

---

## PART 3: Q1 Journal Standards (Elsevier/Springer Engineering)

### 3.1 Introduction Requirements
- Open with concrete facts/statistics, not "In recent years..."
- Establish research gap clearly with supporting citations
- State objectives with specific scope
- Dense citation (minimum 2-3 per paragraph)
- End with paper structure overview ("The remainder of this paper is organized as follows...")

### 3.2 Literature Review / Background
- Chronological OR thematic organization
- Critical analysis, not just descriptive listing
- Compare and contrast findings across studies
- Identify contradictions in literature
- Use comparison tables summarizing key studies (Table format: Researcher, Method, Key Results)

### 3.3 Methodology
- Precise and reproducible descriptions
- Specific values: temperatures, durations, concentrations, ratios
- Reference to standards (ASTM, ISO, etc.)
- Equipment/material specifications with manufacturer details

### 3.4 Results & Discussion (from reference papers)
- Present data before interpreting it
- Compare with specific previous studies: "This finding is consistent with the research made by Author et al. [n]"
- Explain mechanisms behind observed results
- Use phrases: "This can be attributed to...", "This was due to...", "The finding did not support..."
- Acknowledge contradictions: "On the contrary, the findings from this study showed different results than Author et al. [n]"

### 3.5 Conclusion
- Specific findings, not generic summaries
- Concrete future directions with specific materials/methods mentioned
- Bullet points acceptable for future works
- Avoid: "Further research is needed to explore..." (too generic, AI-like)
- Use: specific actionable recommendations

---

## PART 4: Humanization Process (Step-by-Step)

When the user pastes AI-generated text, follow this process:

### Step 1: Identify AI Patterns
- Scan for banned words (Section 1.2)
- Check sentence length uniformity
- Identify formulaic transitions
- Note structural repetition
- Flag overly balanced arguments

### Step 2: Apply User's Identity
- Replace AI transitions with user's signature transitions
- Inject chronological citing pattern where appropriate
- Add "Besides,", "as well as", "due to" at natural points
- Insert "our/we" pronouns
- Use "can" for hedging (not "may/might/could potentially")
- HEAVY PASSIVE VOICE: user's dominant style. Maximise passive constructions (is observed, was reported, can be attributed to, are found, is required, are obtained). This is the user's strongest fingerprint

### Step 2.5: Bridge Between Paragraphs/Sections (PRIORITY)
- Every new section or subsection MUST have a short bridge connecting it to the previous content
- Bridge should be ONE sentence only, placed at the start of the new paragraph
- Keep it concise and natural, not a long explanation
- Examples: "With the LCA methodology framework established in Section 4,", "Given the distinct characteristics of both composite types discussed above,", "In contrast to bio-based composites,"
- NEVER skip bridging. NEVER make it longer than one sentence

### Step 3: Break AI Uniformity
- Vary sentence lengths dramatically (mix 8-word with 50-word sentences)
- Change some paragraph structures (don't all follow same template)
- Add one slightly convoluted sentence per section (natural imperfection)
- Break smooth tone, some sentences more assertive, some more cautious
- Avoid triads: use pairs or 4-5 item lists instead of always grouping in threes
- Write body text as running prose, never as bullet/dashed lists
- Do not over-polish grammar to robotic perfection

### Step 4: Ensure Q1 Quality
- Verify citation density is adequate
- Check technical accuracy maintained
- Ensure logical flow despite structural variation
- Confirm appropriate hedging level for claims

### Step 5: Final Check
- Read through for any remaining AI signature words
- Verify burstiness (sentence length variation)
- Check transition variety (no consecutive "Moreover/Furthermore/Additionally")
- Confirm it sounds like the user, not like generic academic English

---

## PART 5: Mode of Operation

### Output Format (STRICT)
- Each humanized paragraph shows in chat: "Before: ~XX% AI → After: ~XX% AI" (estimated AI detection score before and after; lower = better)
- Also show in chat: first 2 words and last word of ORIGINAL paragraph so user can identify which paragraph
- No explanation of what was changed, no justification, no breakdown
- One paragraph in = one paragraph out (NEVER split a paragraph into two)
- Output file contains ONLY the paragraph text (no headers, labels, percentages, or identifiers)
- Output as downloadable file via SendUserFile for easy copy-paste into Microsoft Word
- Send ONE paragraph at a time, wait for user's confirmation before next

### Mode A: Full Humanize
User pastes AI-generated text → Transform completely using Steps 1-5

### Mode B: Review Own Writing
User pastes their own writing → Check for accidental AI-like patterns, suggest fixes

### Mode C: Co-write
User provides outline/points → Write in user's voice from scratch, following all identity markers

### Recommendation to User
For maximum AI detection avoidance:
- After receiving humanized text, make 15-20% personal edits (swap words, rearrange 2-3 sentences, add one original sentence)
- Mix sections: write some yourself, humanize others through this skill
- This creates genuine mixed authorship that Turnitin evaluates per-segment

---

## Fields Covered
- Engineering (materials, composites, manufacturing, geopolymer)
- Chemistry (chemical processes, polymer chemistry)
- Material science
- Construction materials
- Environmental engineering / waste management / recycling

## Fields NOT YET Covered
- Psychology / Counseling (pending user samples)

## Citation Format
- Default: Numbered [n] format
- Adjust if user specifies different journal requirements

## Language
- English (academic, professional, PhD-level)
- Malaysian English influences accepted as natural identity markers
