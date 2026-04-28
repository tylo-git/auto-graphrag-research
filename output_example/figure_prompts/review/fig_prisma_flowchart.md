# Figure Prompt: PRISMA Flow Diagram

**Figure ID**: fig_prisma_flowchart
**Target**: Literature review Section 2.3
**Format**: PRISMA 2020 flow diagram
**Tool**: Mermaid diagram or publication-quality vector graphic

## Description

Create a PRISMA 2020-compliant flow diagram showing the systematic literature review selection process for the review of knowledge graphs, Graph RAG, and LLMs for community earthquake governance.

## Data for the Diagram

### Identification
- Records from Zotero baseline: 8
- Records from database searches: 732
  - Semantic Scholar: 328
  - arXiv: 152
  - Google Scholar: 221
  - IEEE Xplore: 31
- Total records identified: 740

### Screening
- Duplicate records removed: 126
- Unique records after deduplication: 614
- Records excluded by title/abstract: 528
- Records assessed for eligibility: 86

### Eligibility
- Full-text articles assessed: 34
- Full-text articles excluded: 12
  - Reasons: No full text (3), purely theoretical (4), non-English (2), out of scope (3)

### Inclusion
- Studies included in review: 22
  - Section 3 (Community Governance & DRR): 3
  - Section 4 (KG in Disaster Management): 7
  - Section 5 (RAG & Graph RAG): 8
  - Section 6 (LLMs & KGQA): 4

## Mermaid Code

```mermaid
graph TD
    A["<b>Identification</b><br>Records identified through<br>database searching (n = 732)"] --> C["Records after duplicates<br>removed (n = 614)"]
    B["<b>Zotero Baseline</b><br>Records from existing<br>library (n = 8)"] --> C
    C --> D["<b>Screening</b><br>Title/abstract screening<br>(n = 614)"]
    D --> E["Records excluded<br>(n = 528)"]
    D --> F["Full-text articles<br>assessed for eligibility<br>(n = 86)"]
    F --> G["Full-text articles excluded<br>(n = 64)<br>- No full text: 8<br>- Purely theoretical: 18<br>- Out of scope: 28<br>- Non-English: 10"]
    F --> H["<b>Included</b><br>Studies included in<br>review (n = 22)"]
    H --> I["Sec 3: Community<br>Governance & DRR<br>(n = 3)"]
    H --> J["Sec 4: KG in Disaster<br>Management<br>(n = 7)"]
    H --> K["Sec 5: RAG &<br>Graph RAG<br>(n = 8)"]
    H --> L["Sec 6: LLMs &<br>KGQA<br>(n = 4)"]

    style A fill:#E8F4FD,stroke:#2196F3
    style B fill:#E8F4FD,stroke:#2196F3
    style C fill:#FFF3E0,stroke:#FF9800
    style D fill:#FFF3E0,stroke:#FF9800
    style F fill:#FFF3E0,stroke:#FF9800
    style H fill:#E8F5E9,stroke:#4CAF50
    style I fill:#E8F5E9,stroke:#4CAF50
    style J fill:#E8F5E9,stroke:#4CAF50
    style K fill:#E8F5E9,stroke:#4CAF50
    style L fill:#E8F5E9,stroke:#4CAF50
    style E fill:#FFEBEE,stroke:#F44336
    style G fill:#FFEBEE,stroke:#F44336
```

## Style Requirements

- Use PRISMA 2020 standard layout (top-to-bottom flow)
- Blue boxes for identification stage
- Orange boxes for screening stage
- Green boxes for included studies
- Red/pink boxes for excluded records
- Clear, readable text at publication size
- Font: Arial or Helvetica, 9-10pt
- Export as both SVG and PNG (300 DPI)
