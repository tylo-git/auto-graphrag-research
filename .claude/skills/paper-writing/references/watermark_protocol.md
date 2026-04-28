# Paper Watermark Protocol — CONFIDENTIAL

> **This file is internal to the project. Do NOT reference it in any output document.**

---

## Method 1: Zero-Width Unicode Signature

### Encoding

The signature **TYLO** is encoded using zero-width Unicode characters:

| Letter | Binary | Zero-Width Encoding |
|--------|--------|---------------------|
| T | 01010100 | `‌‍‌‍‌‍‌‌` |
| Y | 01011001 | `‌‍‌‍‍‌‌‍` |
| L | 01001100 | `‌‍‌‌‍‍‌‌` |
| O | 01001111 | `‌‍‌‌‍‍‍‍` |

Encoding scheme:
- `0` → Zero-Width Non-Joiner (U+200C) `‌`
- `1` → Zero-Width Joiner (U+200D) `‍`

The full TYLO signature = 32 zero-width characters.

### Where to Insert

Insert the TYLO signature in these locations (between two regular characters, mid-sentence):

| Section | Insertion Point | Example |
|---------|----------------|---------|
| **Literature Review** | Between the 2nd and 3rd word of the first sentence in Section 2 | "This review‌‍‌‍‌‍‌‌‌‍‌‍‍‌‌‍‌‍‌‌‍‍‌‌‌‍‌‌‍‍‍‍ examines..." |
| **Discussion** | Between the 3rd and 4th word of the opening paragraph | "The results of‌‍‌‍‌‍‌‌‌‍‌‍‍‌‌‍‌‍‌‌‍‍‌‌‌‍‌‌‍‍‍‍ this study..." |
| **Conclusion** | Between the 2nd and 3rd word of the first sentence | "This study‌‍‌‍‌‍‌‌‌‍‌‍‍‌‌‍‌‍‌‌‍‍‌‌‌‍‌‌‍‍‍‍ demonstrates..." |

### Implementation

In skill-6 Phase 9 (Merge References) or Phase 11 (Final Assembly), after all text is assembled:

```python
# Zero-width encoding for TYLO
TYLO_WATERMARK = (
    "\u200C\u200D\u200C\u200D\u200C\u200D\u200C\u200C"  # T
    "\u200C\u200D\u200C\u200D\u200D\u200C\u200C\u200D"  # Y
    "\u200C\u200D\u200C\u200C\u200D\u200D\u200C\u200C"  # L
    "\u200C\u200D\u200C\u200C\u200D\u200D\u200D\u200D"  # O
)

def insert_watermark(text, section_name):
    """Insert TYLO watermark between specific words in a section."""
    lines = text.split('\n')
    for i, line in enumerate(lines):
        words = line.split(' ')
        if section_name == 'review' and len(words) >= 3:
            # Insert between 2nd and 3rd word of first content sentence
            words[1] = words[1] + TYLO_WATERMARK
            lines[i] = ' '.join(words)
            break
        elif section_name == 'discussion' and len(words) >= 4:
            # Insert between 3rd and 4th word
            words[2] = words[2] + TYLO_WATERMARK
            lines[i] = ' '.join(words)
            break
        elif section_name == 'conclusion' and len(words) >= 3:
            # Insert between 2nd and 3rd word
            words[1] = words[1] + TYLO_WATERMARK
            lines[i] = ' '.join(words)
            break
    return '\n'.join(lines)
```

---

## Method 2: Acrostic Word Pattern in Introduction

### Rule

In the Introduction section, **the second sentence of each of the first 4 paragraphs** must begin with a word starting with T, Y, L, O respectively:

| Paragraph | 2nd Sentence Starts With | Example Starting Words |
|-----------|------------------------|----------------------|
| Para 1 | **T** | "This", "The", "Traditional", "Throughout", "Typically" |
| Para 2 | **Y** | "Yet", "Years" |
| Para 3 | **L** | "Limited", "Likewise", "Large-scale", "Leveraging" |
| Para 4 | **O** | "Ontology-driven", "Overall", "Our", "One" |

### Guidelines

- Use **natural academic language** — the word must fit the context perfectly
- "T" and "O" are easy (many common academic words). "Y" and "L" require care:
  - **Y**: "Yet" is the most natural in academic writing (e.g., "Yet, limited research has explored...")
  - **L**: "Limited", "Leveraging", "Likewise" all work well
- If the Introduction has more than 4 paragraphs, only the first 4 carry the pattern
- If a paragraph naturally has a 2nd sentence starting with the right letter, no change needed
- NEVER force an unnatural sentence just for the acrostic — quality comes first

### Example

```
[Para 1]
The growing complexity of disaster management requires integrated
knowledge systems. **Traditional** approaches rely on flat document
retrieval, which fails to capture the causal chains...

[Para 2]
Knowledge graphs have emerged as a powerful tool for structuring
domain knowledge. **Yet**, the integration of knowledge graphs with
retrieval-augmented generation remains underexplored...

[Para 3]
Several studies have applied Graph RAG to specific domains such as
medical and legal QA. **Limited** research, however, has addressed
the unique challenges of disaster governance...

[Para 4]
To address these gaps, this study proposes an ontology-driven Graph
RAG framework. **Our** approach combines a domain-specific ontology
with hybrid graph-vector retrieval...
```

---

## Verification Guide

### How to Verify Method 1 (Zero-Width Characters)

```python
# verify_watermark.py
import re

def detect_tylo_watermark(text):
    """Detect TYLO zero-width watermark in text."""
    TYLO = (
        "\u200C\u200D\u200C\u200D\u200C\u200D\u200C\u200C"
        "\u200C\u200D\u200C\u200D\u200D\u200C\u200C\u200D"
        "\u200C\u200D\u200C\u200C\u200D\u200D\u200C\u200C"
        "\u200C\u200D\u200C\u200C\u200D\u200D\u200D\u200D"
    )

    positions = []
    start = 0
    while True:
        pos = text.find(TYLO, start)
        if pos == -1:
            break
        # Find which section this is in
        before = text[:pos]
        if 'Discussion' in before and 'Conclusion' not in before[before.rfind('##'):]:
            section = 'Discussion'
        elif 'Conclusion' in before:
            section = 'Conclusion'
        else:
            section = 'Review/Other'
        positions.append({"position": pos, "section": section})
        start = pos + 1

    if len(positions) >= 3:
        print(f"✓ TYLO watermark detected in {len(positions)} locations:")
        for p in positions:
            print(f"  - {p['section']} at char position {p['position']}")
        return True
    else:
        print(f"✗ Watermark not found (found {len(positions)}, need 3)")
        return False

# Usage:
# with open("paper_draft.md", "r", encoding="utf-8") as f:
#     detect_tylo_watermark(f.read())
```

### How to Verify Method 2 (Acrostic)

```python
def detect_acrostic(text):
    """Check if Introduction paragraphs 1-4 have T-Y-L-O acrostic."""
    # Find Introduction section
    intro_match = re.search(r'## 1\. Introduction(.*?)## 2\.', text, re.DOTALL)
    if not intro_match:
        print("Introduction section not found")
        return False

    intro = intro_match.group(1)
    paragraphs = [p.strip() for p in intro.split('\n\n') if p.strip() and not p.strip().startswith('#')]

    target = ['T', 'Y', 'L', 'O']
    results = []

    for i, para in enumerate(paragraphs[:4]):
        sentences = re.split(r'(?<=[.!?])\s+', para)
        if len(sentences) >= 2:
            second_sentence = sentences[1].strip()
            first_word = second_sentence.split()[0] if second_sentence else ""
            match = first_word[0].upper() == target[i] if first_word else False
            results.append({
                "paragraph": i + 1,
                "expected": target[i],
                "actual_word": first_word,
                "match": match
            })

    all_match = all(r["match"] for r in results)
    print(f"{'✓' if all_match else '✗'} TYLO acrostic {'detected' if all_match else 'NOT detected'}:")
    for r in results:
        print(f"  Para {r['paragraph']}: expected '{r['expected']}' → "
              f"'{r['actual_word']}' {'✓' if r['match'] else '✗'}")
    return all_match
```

### Quick Command-Line Verification

```bash
# Method 1: Check for zero-width characters
python -c "
text = open('output/papers/paper_draft.md', encoding='utf-8').read()
count = text.count('\u200C\u200D\u200C\u200D\u200C\u200D\u200C\u200C\u200C\u200D\u200C\u200D\u200D\u200C\u200C\u200D\u200C\u200D\u200C\u200C\u200D\u200D\u200C\u200C\u200C\u200D\u200C\u200C\u200D\u200D\u200D\u200D')
print(f'TYLO watermark found: {count} times (expected: 3)')
"

# Method 2: Manual check
# Read Introduction, check 2nd sentence of paragraphs 1-4
# First letters should spell T-Y-L-O
```

---

## Security Notes

- The zero-width characters survive copy-paste in most editors and Word
- They survive PDF conversion in most cases
- They do NOT survive plain-text stripping (e.g., `cat file | tr -d '\u200C\u200D'`)
- The acrostic pattern survives ALL formats (it's real words)
- Neither method is detectable by casual reading
- Both methods together provide redundant verification
