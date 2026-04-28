"""
Draw the 4 failed figures using matplotlib (no external API needed).
These are structured diagrams that can be drawn programmatically.
"""
import sys, os
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

OUT_DIR = "<PROJECT_ROOT>/output/figures/unknown"
os.makedirs(OUT_DIR, exist_ok=True)

# Academic palette
BLUE = '#4A90A4'
NAVY = '#1E3A5F'
ORANGE = '#E69F00'
GREEN = '#009E73'
RED = '#D55E00'
LIGHT_BLUE = '#A8D5E2'
GRAY = '#888888'
LIGHT_GRAY = '#F5F5F5'

plt.rcParams['font.family'] = 'Arial'
plt.rcParams['font.size'] = 10


# ============================================================
# Figure 1: System Architecture
# ============================================================
def draw_system_architecture():
    fig, ax = plt.subplots(1, 1, figsize=(16, 7))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 7)
    ax.axis('off')

    # Block 1: Data Sources
    ax.add_patch(FancyBboxPatch((0.3, 0.5), 2.5, 6, boxstyle="round,pad=0.1",
                                 facecolor=LIGHT_GRAY, edgecolor=GRAY, linewidth=1.5))
    ax.text(1.55, 6.2, 'Multi-Source\nData Input', ha='center', va='top', fontsize=11, fontweight='bold', color=NAVY)
    sources = ['Policy Docs (18)', 'Standards (14)', 'Papers (30)', 'Cases (8)', 'News (23)']
    for i, s in enumerate(sources):
        y = 5.3 - i * 0.9
        ax.add_patch(FancyBboxPatch((0.5, y-0.3), 2.1, 0.6, boxstyle="round,pad=0.05",
                                     facecolor='white', edgecolor=GRAY))
        ax.text(1.55, y, s, ha='center', va='center', fontsize=8)
    ax.text(1.55, 0.7, '113 documents', ha='center', fontsize=8, style='italic', color=GRAY)

    # Arrow 1→2
    ax.annotate('', xy=(3.3, 3.5), xytext=(2.9, 3.5),
                arrowprops=dict(arrowstyle='->', color=NAVY, lw=2))

    # Block 2: Preprocessing
    ax.add_patch(FancyBboxPatch((3.3, 1.5), 2.5, 4, boxstyle="round,pad=0.1",
                                 facecolor='#E8F4FD', edgecolor=BLUE, linewidth=1.5))
    ax.text(4.55, 5.2, 'Data Processing', ha='center', va='top', fontsize=11, fontweight='bold', color=NAVY)
    ax.text(4.55, 4.2, 'Text Extraction\n& Cleaning', ha='center', fontsize=9)
    ax.text(4.55, 3.2, 'Ontology-Tagged\nChunking', ha='center', fontsize=9)
    ax.text(4.55, 2.2, '112 Text Chunks', ha='center', fontsize=9, fontweight='bold', color=BLUE)

    # Arrow 2→3
    ax.annotate('', xy=(6.3, 3.5), xytext=(5.9, 3.5),
                arrowprops=dict(arrowstyle='->', color=NAVY, lw=2))

    # Block 3: P-M-A Knowledge Graph
    ax.add_patch(FancyBboxPatch((6.3, 0.5), 3.5, 6, boxstyle="round,pad=0.1",
                                 facecolor='#FFF8E1', edgecolor=ORANGE, linewidth=1.5))
    ax.text(8.05, 6.2, 'P-M-A Knowledge Graph', ha='center', va='top', fontsize=11, fontweight='bold', color=NAVY)

    # Policy layer
    ax.add_patch(FancyBboxPatch((6.5, 4.8), 3.1, 1.0, boxstyle="round,pad=0.05",
                                 facecolor=LIGHT_BLUE, edgecolor=BLUE, linewidth=1))
    ax.text(8.05, 5.3, 'Policy Layer', ha='center', fontsize=9, fontweight='bold', color=NAVY)
    ax.text(8.05, 4.95, 'PolicyDoc(22) + Clause(189)', ha='center', fontsize=7)

    # Arrow P→M
    ax.annotate('', xy=(8.05, 4.6), xytext=(8.05, 4.8),
                arrowprops=dict(arrowstyle='->', color=NAVY, lw=1.5))
    ax.text(8.8, 4.7, 'MANDATES\n(242)', fontsize=6, color=NAVY)

    # Measure layer
    ax.add_patch(FancyBboxPatch((6.5, 3.2), 3.1, 1.0, boxstyle="round,pad=0.05",
                                 facecolor='#FFF3E0', edgecolor=ORANGE, linewidth=1))
    ax.text(8.05, 3.7, 'Measure Layer', ha='center', fontsize=9, fontweight='bold', color='#E65100')
    ax.text(8.05, 3.35, 'GovernanceMeasure(469)', ha='center', fontsize=7)

    # Arrow M→A
    ax.annotate('', xy=(8.05, 3.0), xytext=(8.05, 3.2),
                arrowprops=dict(arrowstyle='->', color=NAVY, lw=1.5))
    ax.text(8.8, 3.1, 'OPERATIONALIZED\n_BY (530)', fontsize=6, color=NAVY)

    # Action layer
    ax.add_patch(FancyBboxPatch((6.5, 1.6), 3.1, 1.0, boxstyle="round,pad=0.05",
                                 facecolor='#E8F5E9', edgecolor=GREEN, linewidth=1))
    ax.text(8.05, 2.1, 'Action Layer', ha='center', fontsize=9, fontweight='bold', color='#1B5E20')
    ax.text(8.05, 1.75, 'Action(457) + Steps(409)', ha='center', fontsize=7)

    ax.text(8.05, 0.8, '2,191 nodes | 5,141 edges', ha='center', fontsize=8,
            fontweight='bold', color=NAVY, style='italic')

    # Arrow 3→4
    ax.annotate('', xy=(10.3, 3.5), xytext=(9.9, 3.5),
                arrowprops=dict(arrowstyle='->', color=NAVY, lw=2))

    # Block 4: Graph RAG
    ax.add_patch(FancyBboxPatch((10.3, 1.0), 2.8, 5, boxstyle="round,pad=0.1",
                                 facecolor='#F3E5F5', edgecolor='#7B1FA2', linewidth=1.5))
    ax.text(11.7, 5.7, 'Neo4j Graph RAG', ha='center', va='top', fontsize=11, fontweight='bold', color=NAVY)

    ax.add_patch(FancyBboxPatch((10.5, 4.3), 2.4, 1.0, boxstyle="round,pad=0.05",
                                 facecolor='white', edgecolor=BLUE))
    ax.text(11.7, 4.8, 'Graph Retrieval', ha='center', fontsize=9, fontweight='bold')
    ax.text(11.7, 4.45, 'Cypher Multi-hop', ha='center', fontsize=7)

    ax.add_patch(FancyBboxPatch((10.5, 2.9), 2.4, 1.0, boxstyle="round,pad=0.05",
                                 facecolor='white', edgecolor=GREEN))
    ax.text(11.7, 3.4, 'Vector Retrieval', ha='center', fontsize=9, fontweight='bold')
    ax.text(11.7, 3.05, 'FAISS top-5', ha='center', fontsize=7)

    ax.add_patch(FancyBboxPatch((10.5, 1.5), 2.4, 1.0, boxstyle="round,pad=0.05",
                                 facecolor='white', edgecolor=ORANGE))
    ax.text(11.7, 2.0, 'LLM Generation', ha='center', fontsize=9, fontweight='bold')
    ax.text(11.7, 1.65, 'GPT-5-mini', ha='center', fontsize=7)

    # Arrow 4→5
    ax.annotate('', xy=(13.6, 3.5), xytext=(13.2, 3.5),
                arrowprops=dict(arrowstyle='->', color=NAVY, lw=2))

    # Block 5: Chatbot
    ax.add_patch(FancyBboxPatch((13.6, 1.5), 2.2, 4, boxstyle="round,pad=0.1",
                                 facecolor='#E8F5E9', edgecolor=GREEN, linewidth=1.5))
    ax.text(14.7, 5.2, 'Streamlit\nChatbot', ha='center', va='top', fontsize=11, fontweight='bold', color=NAVY)
    items = ['Chinese Interface', 'P-M-A Response', 'Evidence Path', 'Confidence Score']
    for i, item in enumerate(items):
        ax.text(14.7, 4.0 - i*0.7, item, ha='center', fontsize=8)

    ax.text(14.7, 1.7, 'Community\nPractitioners', ha='center', fontsize=8, style='italic', color=GRAY)

    plt.tight_layout()
    path = os.path.join(OUT_DIR, 'fig_system_architecture.png')
    plt.savefig(path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"OK: fig_system_architecture.png ({os.path.getsize(path)} bytes)")


# ============================================================
# Figure 2: KG Pipeline
# ============================================================
def draw_kg_pipeline():
    fig, ax = plt.subplots(1, 1, figsize=(14, 5))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 5)
    ax.axis('off')

    steps = [
        ('1. Schema\nInit', LIGHT_BLUE, BLUE),
        ('2. Taxonomy\nNodes', LIGHT_BLUE, BLUE),
        ('3. Data\nChunking', '#FFF3E0', ORANGE),
        ('4. LLM\nExtraction', '#FFF3E0', ORANGE),
        ('5. Chain\nValidation', '#E8F5E9', GREEN),
        ('6. Graph\nImport', '#E8F5E9', GREEN),
        ('7. Knowledge\nFusion', '#F3E5F5', '#7B1FA2'),
        ('8. Vector\nStore', '#F3E5F5', '#7B1FA2'),
    ]

    for i, (label, fc, ec) in enumerate(steps):
        x = 0.5 + i * 1.7
        ax.add_patch(FancyBboxPatch((x, 1.5), 1.4, 2, boxstyle="round,pad=0.1",
                                     facecolor=fc, edgecolor=ec, linewidth=1.5))
        ax.text(x + 0.7, 2.5, label, ha='center', va='center', fontsize=9, fontweight='bold')

        if i < len(steps) - 1:
            ax.annotate('', xy=(x + 1.7, 2.5), xytext=(x + 1.4, 2.5),
                        arrowprops=dict(arrowstyle='->', color=NAVY, lw=1.5))

    # Bottom stats
    ax.text(7, 0.7, '113 docs → 112 chunks → 121 extractions → 2,191 nodes + 5,141 edges',
            ha='center', fontsize=10, style='italic', color=NAVY)

    ax.text(7, 4.2, '9-Step Knowledge Graph Construction Pipeline',
            ha='center', fontsize=14, fontweight='bold', color=NAVY)

    plt.tight_layout()
    path = os.path.join(OUT_DIR, 'fig_kg_pipeline.png')
    plt.savefig(path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"OK: fig_kg_pipeline.png ({os.path.getsize(path)} bytes)")


# ============================================================
# Figure 3: P-M-A Ontology Schema
# ============================================================
def draw_ontology_schema():
    fig, ax = plt.subplots(1, 1, figsize=(12, 8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis('off')

    ax.text(6, 7.5, 'P-M-A Hierarchical Ontology Schema', ha='center',
            fontsize=14, fontweight='bold', color=NAVY)

    # Policy Layer
    ax.add_patch(FancyBboxPatch((0.5, 5.5), 11, 1.5, boxstyle="round,pad=0.1",
                                 facecolor=LIGHT_BLUE, edgecolor=BLUE, linewidth=2, alpha=0.3))
    ax.text(0.7, 6.7, 'Policy Layer', fontsize=12, fontweight='bold', color=NAVY)

    policy_entities = [('PolicyDocument\n(22)', 1.5), ('PolicyClause\n(189)', 4.5),
                       ('TechnicalStandard\n(8)', 7.5)]
    for label, x in policy_entities:
        ax.add_patch(FancyBboxPatch((x-0.8, 5.7), 2.2, 1, boxstyle="round,pad=0.05",
                                     facecolor='white', edgecolor=BLUE, linewidth=1.5))
        ax.text(x+0.3, 6.2, label, ha='center', va='center', fontsize=8)

    # CONTAINS arrow
    ax.annotate('', xy=(3.7, 6.2), xytext=(2.9, 6.2),
                arrowprops=dict(arrowstyle='->', color=BLUE, lw=1.5))
    ax.text(3.3, 6.5, 'CONTAINS\n(194)', ha='center', fontsize=6, color=BLUE)

    # MANDATES arrow down
    ax.annotate('', xy=(4.8, 5.3), xytext=(4.8, 5.7),
                arrowprops=dict(arrowstyle='->', color=NAVY, lw=2))
    ax.text(5.6, 5.5, 'MANDATES (242)', fontsize=7, color=NAVY, fontweight='bold')

    # Measure Layer
    ax.add_patch(FancyBboxPatch((0.5, 3.2), 11, 1.5, boxstyle="round,pad=0.1",
                                 facecolor='#FFF3E0', edgecolor=ORANGE, linewidth=2, alpha=0.3))
    ax.text(0.7, 4.4, 'Measure Layer', fontsize=12, fontweight='bold', color='#E65100')

    measure_entities = [('GovernanceMeasure\n(469)', 3), ('MeasureCategory\n(8)', 7),
                        ('GovernancePhase\n(4)', 10)]
    for label, x in measure_entities:
        ax.add_patch(FancyBboxPatch((x-1, 3.4), 2.4, 1, boxstyle="round,pad=0.05",
                                     facecolor='white', edgecolor=ORANGE, linewidth=1.5))
        ax.text(x+0.2, 3.9, label, ha='center', va='center', fontsize=8)

    # OPERATIONALIZED_BY arrow down
    ax.annotate('', xy=(3.2, 3.0), xytext=(3.2, 3.4),
                arrowprops=dict(arrowstyle='->', color=NAVY, lw=2))
    ax.text(4.2, 3.2, 'OPERATIONALIZED_BY (530)', fontsize=7, color=NAVY, fontweight='bold')

    # Action Layer
    ax.add_patch(FancyBboxPatch((0.5, 0.8), 11, 1.5, boxstyle="round,pad=0.1",
                                 facecolor='#E8F5E9', edgecolor=GREEN, linewidth=2, alpha=0.3))
    ax.text(0.7, 2.0, 'Action Layer', fontsize=12, fontweight='bold', color='#1B5E20')

    action_entities = [('CommunityAction\n(457)', 2), ('ExecutionStep\n(409)', 5),
                       ('ResourceReq\n(241)', 8), ('Organization\n(198)', 10.5)]
    for label, x in action_entities:
        ax.add_patch(FancyBboxPatch((x-0.9, 1.0), 2.2, 1, boxstyle="round,pad=0.05",
                                     facecolor='white', edgecolor=GREEN, linewidth=1.5))
        ax.text(x+0.2, 1.5, label, ha='center', va='center', fontsize=8)

    # HAS_STEP arrow
    ax.annotate('', xy=(4.1, 1.5), xytext=(3.3, 1.5),
                arrowprops=dict(arrowstyle='->', color=GREEN, lw=1))
    ax.text(3.7, 1.8, 'HAS_STEP', fontsize=6, color=GREEN)

    plt.tight_layout()
    path = os.path.join(OUT_DIR, 'fig_ontology_schema.png')
    plt.savefig(path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"OK: fig_ontology_schema.png ({os.path.getsize(path)} bytes)")


# ============================================================
# Figure 4: PRISMA Flowchart
# ============================================================
def draw_prisma():
    fig, ax = plt.subplots(1, 1, figsize=(10, 10))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis('off')

    ax.text(5, 9.5, 'PRISMA 2020 Flow Diagram', ha='center',
            fontsize=14, fontweight='bold', color=NAVY)

    # Identification
    ax.add_patch(FancyBboxPatch((0.5, 8.0), 3.5, 1.2, boxstyle="round,pad=0.1",
                                 facecolor=LIGHT_BLUE, edgecolor=BLUE, linewidth=1.5))
    ax.text(2.25, 8.6, 'Database Search\nn = 732', ha='center', fontsize=10, fontweight='bold')

    ax.add_patch(FancyBboxPatch((5.5, 8.0), 3.5, 1.2, boxstyle="round,pad=0.1",
                                 facecolor=LIGHT_BLUE, edgecolor=BLUE, linewidth=1.5))
    ax.text(7.25, 8.6, 'Zotero Baseline\nn = 8', ha='center', fontsize=10, fontweight='bold')

    # Arrow down
    ax.annotate('', xy=(5, 7.5), xytext=(2.25, 8.0),
                arrowprops=dict(arrowstyle='->', color=NAVY, lw=1.5))
    ax.annotate('', xy=(5, 7.5), xytext=(7.25, 8.0),
                arrowprops=dict(arrowstyle='->', color=NAVY, lw=1.5))

    # Deduplication
    ax.add_patch(FancyBboxPatch((2.5, 6.5), 5, 1, boxstyle="round,pad=0.1",
                                 facecolor='#FFF3E0', edgecolor=ORANGE, linewidth=1.5))
    ax.text(5, 7.0, 'After deduplication: n = 614', ha='center', fontsize=10, fontweight='bold')

    ax.annotate('', xy=(5, 6.0), xytext=(5, 6.5),
                arrowprops=dict(arrowstyle='->', color=NAVY, lw=1.5))

    # Screening
    ax.add_patch(FancyBboxPatch((2.5, 5.0), 5, 1, boxstyle="round,pad=0.1",
                                 facecolor='#FFF3E0', edgecolor=ORANGE, linewidth=1.5))
    ax.text(5, 5.5, 'Title/Abstract Screening\nn = 614', ha='center', fontsize=10, fontweight='bold')

    # Excluded
    ax.add_patch(FancyBboxPatch((8, 5.0), 1.8, 1, boxstyle="round,pad=0.1",
                                 facecolor='#FFEBEE', edgecolor=RED, linewidth=1.5))
    ax.text(8.9, 5.5, 'Excluded\nn = 528', ha='center', fontsize=9, color=RED)
    ax.annotate('', xy=(8, 5.5), xytext=(7.5, 5.5),
                arrowprops=dict(arrowstyle='->', color=RED, lw=1.5))

    ax.annotate('', xy=(5, 4.5), xytext=(5, 5.0),
                arrowprops=dict(arrowstyle='->', color=NAVY, lw=1.5))

    # Eligibility
    ax.add_patch(FancyBboxPatch((2.5, 3.5), 5, 1, boxstyle="round,pad=0.1",
                                 facecolor='#FFF3E0', edgecolor=ORANGE, linewidth=1.5))
    ax.text(5, 4.0, 'Full-text Assessment\nn = 86', ha='center', fontsize=10, fontweight='bold')

    ax.add_patch(FancyBboxPatch((8, 3.5), 1.8, 1, boxstyle="round,pad=0.1",
                                 facecolor='#FFEBEE', edgecolor=RED, linewidth=1.5))
    ax.text(8.9, 4.0, 'Excluded\nn = 64', ha='center', fontsize=9, color=RED)
    ax.annotate('', xy=(8, 4.0), xytext=(7.5, 4.0),
                arrowprops=dict(arrowstyle='->', color=RED, lw=1.5))

    ax.annotate('', xy=(5, 3.0), xytext=(5, 3.5),
                arrowprops=dict(arrowstyle='->', color=NAVY, lw=1.5))

    # Included
    ax.add_patch(FancyBboxPatch((2.5, 2.0), 5, 1, boxstyle="round,pad=0.1",
                                 facecolor='#E8F5E9', edgecolor=GREEN, linewidth=2))
    ax.text(5, 2.5, 'Studies Included: n = 22', ha='center', fontsize=11, fontweight='bold', color='#1B5E20')

    # Section breakdown
    sections = [
        ('Sec 2.3: Community\nGovernance (3)', 1),
        ('Sec 2.4: KG in\nDisaster (7)', 3.5),
        ('Sec 2.5: RAG &\nGraph RAG (8)', 6),
        ('Sec 2.6: LLMs\n& KGQA (4)', 8.5),
    ]
    for label, x in sections:
        ax.add_patch(FancyBboxPatch((x-0.3, 0.3), 2.2, 1.2, boxstyle="round,pad=0.05",
                                     facecolor='#E8F5E9', edgecolor=GREEN, linewidth=1))
        ax.text(x+0.8, 0.9, label, ha='center', va='center', fontsize=7)

    ax.annotate('', xy=(2.5, 1.5), xytext=(5, 2.0),
                arrowprops=dict(arrowstyle='->', color=GREEN, lw=1))

    plt.tight_layout()
    path = os.path.join(OUT_DIR, 'fig_prisma_flowchart.png')
    plt.savefig(path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"OK: fig_prisma_flowchart.png ({os.path.getsize(path)} bytes)")


if __name__ == '__main__':
    print("Drawing 4 figures with matplotlib...")
    draw_system_architecture()
    draw_kg_pipeline()
    draw_ontology_schema()
    draw_prisma()
    print("\nAll 4 figures generated!")
