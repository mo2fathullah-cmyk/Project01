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

### 1.2 Banned Words, Phrases & Symbols (AI Signatures)
NEVER use these, they are strong AI signals:
- Em dash " — " or en dash " – " (STRICTLY BANNED, user pantang this symbol, use commas or parentheses instead)
- "delve", "delves into"
- "moreover" (at sentence start)
- "furthermore" (overuse)
- "it is important to note"
- "groundbreaking", "game-changing"
- "tapestry", "landscape" (metaphorical)
- "profound", "profoundly"
- "multifaceted"
- "pivotal"
- "nuanced"
- "comprehensive" (overuse)
- "underscores", "underscored"
- "in today's rapidly evolving"
- "it is worth noting that"
- "plays a crucial role" (repetitive use)

### 1.3 Structural Patterns to AVOID
- Uniform sentence length (all 20-25 words) — AI signature
- Identical paragraph structure repeated (topic sentence > support > conclusion, every time)
- Too-balanced arguments (always "on one hand... on the other hand")
- Perfectly smooth tone from start to finish — no variation in emphasis
- Formulaic transitions used consecutively ("Moreover,... Furthermore,... Additionally,...")
- Overuse of passive voice uniformly throughout
- Lists of exactly 3 items consistently

### 1.4 What Turnitin Does NOT Detect
- Writing prompts, drafts, or revision history
- Keystrokes, browser activity, or writing process
- Identity of writer or intent
- Content accuracy or plagiarism (separate from AI score)
- Non-English text (paraphrase detection: English only)

### 1.5 False Positive Risks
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
- Passive voice: heavy but natural (is/are/was/were = 142 occurrences in one chapter)
- Active voice: used when citing others' work ("Author et al. [n] investigated...")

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

### Step 3: Break AI Uniformity
- Vary sentence lengths dramatically (mix 8-word with 50-word sentences)
- Change some paragraph structures (don't all follow same template)
- Add one slightly convoluted sentence per section (natural imperfection)
- Break smooth tone — some sentences more assertive, some more cautious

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
