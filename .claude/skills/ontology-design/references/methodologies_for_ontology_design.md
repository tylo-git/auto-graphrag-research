# A Practical Guide to Building Ontologies

> Synthesized from *Building Ontologies with Basic Formal Ontology* (Arp, Smith & Spear, 2015) and *Methodologies for Ontology Development* (Jones, Bench-Capon & Visser).

---

## 1. What Is an Ontology?

An ontology is a **representational artifact**, comprising a taxonomy as its core, whose representations are intended to designate **universals, defined classes, and certain relations between them**.

Unlike a mere glossary or terminology list, an ontology not only contains terms and their definitions but also makes the relations among these terms formally explicit, rendering them understandable to both humans and computers.

### 1.1 Core Objectives of Ontologies

- Enable **interoperability** of data across heterogeneous systems
- Support knowledge **sharing and reuse**
- Provide computers with **semantic understanding** of data
- Eliminate terminological ambiguity through precise definitions, preventing errors rooted in imprecise thinking

### 1.2 Ontology vs. Concepts: The Realist Stance

Two fundamental philosophical orientations underpin ontology design:

- **Concept Orientation**: Holds that ontologies represent concepts in human minds. The canonical definition here is Gruber's: "An ontology is a formal specification of a shared conceptualization."
- **Realist Orientation**: Holds that ontologies represent **entities in reality**, not mental concepts. This is the stance adopted by BFO.

The realist stance helps avoid common errors such as the **use-mention confusion**—e.g., defining "living subject" as "a subtype of Entity representing an organism" conflates the thing itself with its representation.

---

## 2. Types of Ontologies

### 2.1 By Generality

| Type | Description | Examples |
|------|-------------|----------|
| **Top-level Ontology** | Domain-neutral; contains the most general categories applicable to all scientific disciplines | BFO, DOLCE, SUMO |
| **Domain Ontology** | Domain-specific; contains terms applicable only to a particular discipline | Gene Ontology, FMA, ChEBI |

### 2.2 By Purpose

| Type | Description | Examples |
|------|-------------|----------|
| **Reference Ontology** | Intended as a canonical, comprehensive representation of entities in a given domain | FMA, Gene Ontology, Cell Ontology |
| **Application Ontology** | Created to accomplish a specified local task | SAPPHIRE (public health surveillance) |

### 2.3 Formal vs. Material Ontologies

- **Formal Ontology**: Domain-neutral; contains only the most general terms—such as "object" and "process"—that apply across all scientific disciplines.
- **Material Ontology**: Domain-specific; contains terms—such as "cell" or "carburetor"—applicable only to a subset of disciplines.

---

## 3. General Principles of Ontology Design

### 3.1 Eight Foundational Design Principles

The following principles are drawn from BFO best practice:

#### Principle 1: Realism

The goal of an ontology is to describe reality. Ontologies are representations of reality, not of people's concepts, mental representations, or uses of language.

#### Principle 2: Perspectivalism

Reality is too complex and variegated to be embraced in its totality within a single scientific theory. Two distinct scientific theories may both be equally accurate representations of one and the same reality. For example, it is equally legitimate to examine living organisms from a molecular biology perspective as from the perspective of organ systems.

**Implication for ontology design**: Do not attempt to represent all portions and features of reality in a single ontology. Adopt a modular approach, with each module maintained by experts in the corresponding discipline.

#### Principle 3: Fallibilism

Even our best current scientific theories may contain false statements. Ontologies, like scientific theories, are revisable in light of new discoveries.

**Specific implications**:
- Every ontology must have sophisticated strategies for tracking successive versions.
- Every ontology needs a tracking service for users to point out errors and gaps.

#### Principle 4: Adequatism

The entities in any given domain should be taken seriously on their own terms, not reduced to other kinds of entities. All scientific disciplines are prima facie of equal worth in providing representations of what exists in reality.

#### Principle 5: The Principle of Reuse

The first step in ontology development should always be to examine existing ontology resources and identify content that meets scientific and ontological standards. However, since many existing ontologies are of poor quality, due diligence is required in evaluating potential candidates for reuse.

#### Principle 6: Balance Utility and Realism

Sacrificing realism to address considerations of short-term utility when building an ontology may be detrimental to the ontology's longer-term utility.

#### Principle 7: Open-Ended Process

Scientific ontologies will always be subject to the need for update in light of advances in knowledge. Ontology design, maintenance, and updating is an ongoing process.

#### Principle 8: The Principle of Low-Hanging Fruit

When designing a domain ontology, begin by identifying the features of the subject matter that are easiest and clearest to understand and define. Start by categorizing the simple universals and relations first, then progress step by step to more complex entities within the domain.

---

## 4. Survey of Major Methodologies

The following methodologies are drawn from Jones et al.'s systematic survey of ontology development methods:

### 4.1 TOVE (Toronto Virtual Enterprise)

The TOVE methodology emphasizes ontology evaluation and proceeds through six steps:

1. **Motivating Scenarios**: Begin with a set of problems encountered in a particular enterprise, often in the form of story problems or examples.
2. **Informal Competency Questions**: Requirements of the ontology, based on the motivating scenario, described as informal questions that the ontology must be able to answer.
3. **Terminology Specification**: Objects, attributes, and relations of the ontology are formally specified (usually in first-order logic).
4. **Formal Competency Questions**: Requirements are formalized in terms of the formally defined terminology.
5. **Axiom Specification**: Axioms specifying the definition of terms and constraints on their interpretations are given in first-order logic.
6. **Completeness Theorems**: An evaluation stage that assesses the ontology's competency by defining conditions under which solutions to the competency questions are complete.

**Strengths**: Particularly strong emphasis on evaluation mechanisms; completeness theorems are useful for assessing extendibility.

**Limitations**: Motivating scenarios represent only one way of describing tasks; a comprehensive methodology would need to incorporate other types of representation.

### 4.2 Enterprise Model Approach

Based on the experience of developing the Enterprise ontology, this provides four steps:

1. **Identify Purpose**: Determines the level of formality at which the ontology should be described.
2. **Identify Scope**: A "Specification" is produced outlining the range of information the ontology must characterize, using motivating scenarios and competency questions, or through "brainstorming and trimming."
3. **Formalisation**: Create formal definitions and axioms of terms in the Specification.
4. **Formal Evaluation**: Using general criteria or criteria specific to the ontology, such as checking against purpose or competency questions.

**Key feature**: Clearly distinguishes between informal and formal phases of ontology construction.

### 4.3 METHONTOLOGY

METHONTOLOGY identifies the following activities involved in ontology development:

1. **Specification**: Identify the purpose (including intended users, scenarios of use, degree of formality) and scope of the ontology.
2. **Knowledge Acquisition**: Largely parallel with Step 1; any type of knowledge source and elicitation method can be used.
3. **Conceptualisation**: Domain terms are identified as concepts, instances, verbs, relations, or properties.
4. **Integration**: Definitions from other ontologies are incorporated to achieve uniformity.
5. **Implementation**: The ontology is formally represented in a language such as Ontolingua.
6. **Evaluation**: Heavy emphasis on checking for incompleteness, inconsistencies, and redundancies.
7. **Documentation**: Collation of documents resulting from other activities.

**Life cycle model**: Based on iterative refinement of a prototype. The ontology passes through the states: specification → conceptualisation → formalisation → integration → implementation → maintenance.

**Most distinctive aspect**: Comprehensive attention to the maintenance stage.

### 4.4 KBSI IDEF5

IDEF5 is designed to assist in the creation, modification, and maintenance of ontologies. Since ontological analyses are necessarily open-ended, it avoids a "cookbook" approach and instead provides a general procedure with guidelines:

1. **Organising and Scoping**: Establish the purpose, viewpoint, and context for the ontology development project.
2. **Data Collection**: Acquire raw data using typical knowledge acquisition techniques such as protocol analysis and expert interviews.
3. **Data Analysis**: Extract the ontology from collected data (list domain objects → identify boundary objects → identify internal systems).
4. **Initial Ontology Development**: Develop a preliminary ontology containing proto-concepts.
5. **Ontology Refinement and Validation**: Iteratively refine and test proto-concepts through deductive validation.

**Notable features**: Provides a library of commonly used relations (classification, mereological, temporal, spatial, influence, dependency, and case relations). Uses two representation languages: a graphical schematic language for communication and a more structured elaboration language based on KIF.

### 4.5 Methodology Comparison

| Dimension | TOVE | Enterprise | METHONTOLOGY | IDEF5 |
|-----------|------|-----------|--------------|-------|
| **Starting point** | Motivating scenarios | Purpose identification | Specification document | Purpose and scope |
| **Model type** | Stage-based | Stage-based | Evolving prototype | Evolving prototype |
| **Evaluation approach** | Completeness theorems | General/specific criteria | V&V techniques | Deductive validation |
| **Emphasis on reuse** | Moderate | Moderate | Strong (integration stage) | Moderate |
| **Maintenance focus** | Formal techniques | General | Comprehensive | General |

---

## 5. Concrete Steps for Domain Ontology Design

The following steps synthesize BFO best practice and cross-methodology consensus:

### Step 1: Explicitly Demarcate the Subject Matter

Answer the following questions:

- What part of reality is this ontology an ontology of?
- What domain universals and relations need to be represented?
- What domain-specific terms should be used to represent these universals and relations?
- What levels of granularity are salient? (molecules, cells, organs, organisms, populations?)

**Example**: The Foundational Model of Anatomy (FMA) describes its scope as "strictly constrained to 'pure' anatomy, i.e., the structural organization of the body," thereby explicitly excluding functional anatomy, surgical anatomy, etc.

### Step 2: Gather Information

- Identify the most common general terms (approximately 50) from relevant ontologies and standard textbooks.
- Analyze to remove redundancies.
- Follow the **Principle of Reuse**: always examine existing ontology resources first.

### Step 3: Construct the Hierarchy

- Arrange terms in order from more general to more specific.
- Establish is_a (subtype) relations across the hierarchy.
- Definition of is_a: A is_a B if and only if A and B are types, and all instances of type A are also instances of type B.

### Step 4: Regimentation

Ensure consistency along three dimensions:

**a. Logical, philosophical, and scientific coherence**
- Check for circular definitions
- Check for use-mention confusions
- Check for cross-classification or incompleteness

**b. Coherence and compatibility with neighboring ontologies**
- Use a shared top-level ontology (e.g., BFO)
- Ensure cross-ontology consistency in terms and relations

**c. Human understandability**
- Formulate clear, human-readable definitions for every term
- Use Aristotelian definitions (genus + differentia)

### Step 5: Formal Encoding

- Transform natural language definitions into a computer-usable format.
- Use an ontology editing tool (e.g., Protégé).
- Employ a standard ontology language (e.g., OWL).

**Note**: While the process is top-down in nature, in practice it involves extensive feedback loops and iteration between successive steps.

---

## 6. Taxonomy Design

The taxonomy is the backbone of any ontology—a hierarchical structure organized by is_a relations.

### 6.1 Classification Principles

Follow the Aristotelian genus-differentia method:

- Each type (species) is defined relative to its superordinate type (genus) by means of a **differentia**—the defining characteristic(s) that make the species more specific than its genus and distinguish it from sibling species.

**Example** (from the Porphyrian Tree):
```
Material Substance
├── Animate (Living) Entity          [differentia: being alive]
│   ├── Living Entity with Sensation (Animal)   [differentia: having sensation]
│   │   ├── Rational Animal (Human)              [differentia: being rational]
│   │   └── Non-rational Animal
│   └── Living Entity without Sensation (Vegetation)
└── Non-animate Entity
```

### 6.2 MENELAS Classification Principles

Four practical principles from the MENELAS project for developing taxonomic knowledge:

1. **Similarity**: A subclass must be of the same type as its parent.
2. **Specificity**: A subclass must have some differentia distinguishing it from its parent.
3. **Opposition**: Subclasses of a concept are incompatible with each other.
4. **Unique Semantic Axis**: Subclasses of a concept should differ from the parent along some common property or "axis."

### 6.3 Rules of Thumb: Does a General Term Pick Out a Universal?

A single general term that yields a positive answer to all (or almost all) of these questions is a strong positive indication that it refers to a universal:

1. Can we point to (or identify through experimental assays) particular entities to which the term applies?
2. Is the referent repeatable, or multiply instantiable, in the strong sense of having an open-ended family of instances?
3. Is the general term logically non-decomposable into simpler general terms?
4. Is the general term (or some synonym thereof) used in the formulation of multiple scientific laws?
5. If the term is composed of other terms, are all of these themselves general terms?

---

## 7. Best Practices for Terms, Definitions, and Classification

### 7.1 Aristotelian Definitions

Every term in an ontology (with the exception of some very general terms) must be provided with a definition. The definition should specify how instances of the universal represented by the relevant term are differentiated from other instances of the universal designated by its parent term.

**Format**: X =def. a Y (genus) that has Z characteristics (differentia)

**Example**:
```
lymphocyte of B lineage =def. a lymphocyte that has CD19 molecules
on its plasma membrane but does not have CD3 molecules on its
plasma membrane
```

### 7.2 Common Errors to Avoid in Definitions

1. **Circular definitions**: Using the defined term within its own definition. E.g., "a container is a container of other entities."
2. **Use-mention confusion**: Conflating an object with its representation. E.g., defining "living subject" as "a subtype of Entity representing an organism."
3. **Vagueness and ambiguity**: Using imprecise or polysemous language.
4. **Inconsistent terminology**: Using different names for the same entity across contexts without explanation.

### 7.3 Universals vs. Defined Classes

| | Universals | Defined Classes |
|---|---|---|
| **Definition** | Repeatable, multiply instantiable general features of reality | Maximal collections of particulars demarcated by human-defined selection criteria |
| **Examples** | Cell membrane, mammal, H₂O molecule | "Woman with green eyes," "smoker in Leipzig" |
| **Role in ontology** | Primary objects of representation | Often included for practical purposes |
| **Scientific laws** | Typically appear in scientific laws | Typically do not appear in scientific laws |

---

## 8. Relations

Relations are a vital component of any ontology. Building a comprehensive ontology requires knowing not only what universals exist in a domain, but also what kinds of relations hold between them.

### 8.1 Three Kinds of Binary Relations

1. **Universal–Universal Relations**
   - Paradigm example: is_a (subtype) relation. E.g., "protein molecule is_a molecule."
   - Other examples: part_of, has_role, preceded_by, etc.

2. **Universal–Particular Relations**
   - Paradigm example: instantiates relation. E.g., "these particular stellar cells under the microscope instantiate the universal stellar cell."

3. **Particular–Particular Relations**
   - Paradigm example: part_of (mereological). E.g., "John's left leg part_of John."

### 8.2 Commonly Used Relation Types

Drawing on the IDEF5 library of commonly used relations:

- **Classification relations**: is_a (subtype), instance_of (instantiation)
- **Mereological relations**: part_of, has_part
- **Temporal relations**: preceded_by, occurs_during
- **Spatial relations**: located_in, adjacent_to, contained_in
- **Participation relations**: participates_in, has_agent
- **Dependency relations**: depends_on, derives_from
- **Functional relations**: has_role, has_function

---

## 9. Top-Level Ontology and BFO

### 9.1 Why a Top-Level Ontology Is Needed

When different research groups develop domain ontologies independently without a shared top-level framework, the result is information silos. A shared top-level ontology provides:

- A unified definitional basis for the root nodes of each domain ontology
- Cross-domain semantic interoperability
- Quality assurance mechanisms for ontology development

### 9.2 The Basic Architecture of BFO

Basic Formal Ontology (BFO) is one of the most widely used top-level ontologies, with over 130 public-domain ontologies built on its basis. BFO's top-level distinction:

- **Continuants**: Three-dimensional entities that continue to exist through time (e.g., planets, molecules, organs)
- **Occurrents**: Entities that are spread out not just in space but also in time (e.g., a baseball game, the movement of a planet in its orbit)

### 9.3 The Strategy of Downward Population

The recommended approach is to use the mechanism of Aristotelian definitions to populate domain ontologies downward from a shared top level. This strategy helps:

- Ensure that all ontologies share a common high-level ontological architecture
- Increase flexibility in training
- Enable more effective governance and quality assurance
- Promote mutual inspection and improvement across different ontology development teams

---

## 10. Evaluation and Maintenance

### 10.1 Evaluation Strategies

Synthesizing evaluation approaches across methodologies:

| Method | Source | Description |
|--------|--------|-------------|
| **Competency question testing** | TOVE | Verify that the ontology can answer its expected competency questions |
| **Completeness theorems** | TOVE | Define conditions under which solutions to the competency questions are complete |
| **Inconsistency checking** | METHONTOLOGY | Check for logical contradictions within the ontology |
| **Incompleteness checking** | METHONTOLOGY | Check for missing concepts, relations, or axioms |
| **Redundancy checking** | METHONTOLOGY | Check for unnecessary duplication |
| **Deductive validation** | IDEF5 | "Instantiate" ontology structures with actual data and compare results |
| **Purpose alignment checking** | Enterprise | Verify that the ontology fulfills its intended purpose |

### 10.2 Completeness Criteria (PLINIUS)

Completeness can be decomposed into two sub-criteria:

1. **Coverage**: Is every concept of interest covered?
2. **Granularity**: Is every relevant distinction made?

### 10.3 Ongoing Maintenance

Ontology maintenance is a continuous process requiring:

- Version control and change tracking
- User feedback mechanisms
- Regular review and updating
- Coordination with neighboring ontologies

---

## 11. Supplementary Methods and Practical Tips

### 11.1 Ontology Reuse Strategies (from Ontolingua)

Four modes of reuse:

1. **Inclusion**: The vocabulary of ontology A is translated into the vocabulary of ontology B, and translated axioms are added.
2. **Polymorphic Refinement**: A definition from one ontology is included and refined.
3. **Restriction**: A restricted version of one ontology is included in another.
4. **Cyclic Inclusion**: Leveraging the transitivity of inclusion to support circular references.

### 11.2 Guarino's Predicate Analysis

A method for determining which terms should be defined as classes and which as roles:

- **Sortal predicates**: Allow us to identify a thing as a particular kind (e.g., "apple(X)").
  - Must be **countable**: the predicate allows a given object to be identified.
  - Must be **temporally stable**: if the predicate holds at one time, it holds at another.
- **Substantial sortals**: Ontologically rigid—cannot lose the property without losing identity → should be defined as **classes**.
- **Non-substantial sortals**: → should be defined as **roles**.

### 11.3 Heuristics from Mikrokosmos

- If something has a fixed position in time and/or space, it is an **instance**; if not, it is a **concept**.
- Do not create specialized events as new concepts unless they are significantly different from existing concepts.

### 11.4 Modular Design (CommonKADS / KACTUS)

- Assemble ontologies from a library of small-scale ontologies.
- Define mapping functions between ontologies:
  - Type (i): No change in semantics of the mapped ontology.
  - Type (ii): A change occurs in semantics as an interpretation takes place.
- Support selection of relevant ontologies using an indexing schema along three dimensions: task type, problem-solving method, and domain type.

---

## 12. Practical Checklist

### Before You Begin

- [ ] Explicitly answer: "What part of reality is this ontology an ontology of?"
- [ ] Survey existing ontology resources in and around the domain
- [ ] Select an appropriate top-level ontology (BFO recommended)
- [ ] Determine target levels of granularity
- [ ] Identify target users and use cases

### Term Collection

- [ ] Collect approximately 50 core general terms from introductory textbook chapters
- [ ] Review relevant terms in existing ontologies
- [ ] Remove redundancies and synonyms
- [ ] Start with simple, clear terms (Principle of Low-Hanging Fruit)

### Taxonomy Construction

- [ ] Arrange terms from general to specific
- [ ] Every is_a relation conforms to definition (all instances of child are instances of parent)
- [ ] No cross-classification in the taxonomy
- [ ] Sibling classes at the same level satisfy mutual exclusivity
- [ ] Every child class has a clearly stated differentia

### Definition Writing

- [ ] Every term has an Aristotelian definition (genus + differentia)
- [ ] No circular definitions
- [ ] No use-mention confusions
- [ ] Definitions are precise and unambiguous
- [ ] Definitions are both human-readable and machine-processable

### Relations

- [ ] All relation types used are explicitly defined with their semantics
- [ ] Relation properties are annotated (e.g., transitivity, symmetry)
- [ ] Cross-ontology relation references are consistent

### Evaluation and Release

- [ ] Competency question testing passed
- [ ] Consistency checking passed
- [ ] Completeness and redundancy checking passed
- [ ] Version control established
- [ ] User feedback mechanism in place
- [ ] All design decisions documented

---

## 13. References

### Core References

- Arp, R., Smith, B., & Spear, A.D. (2015). *Building Ontologies with Basic Formal Ontology*. MIT Press.
- Jones, D., Bench-Capon, T., & Visser, P. *Methodologies for Ontology Development*.

### Methodology Sources

- Grüninger, M. & Fox, M.S. (1995). Methodology for the Design and Evaluation of Ontologies. *IJCAI-95 Workshop*.
- Uschold, M. (1996). Building Ontologies: Towards A Unified Methodology.
- Fernández, M., Gómez-Pérez, A. & Juristo, N. (1997). METHONTOLOGY. *AAAI-97 Spring Symposium*.
- KBSI (1994). The IDEF5 Ontology Description Capture Method Overview.
- Guarino, N., Carrara, M. & Giaretta, P. (1994). An Ontology of Meta-Level Categories.

### Tools and Resources

- **Protégé**: Ontology editing tool (https://protege.stanford.edu)
- **OBO Foundry**: Open Biological and Biomedical Ontologies (http://obofoundry.org)
- **BFO**: Basic Formal Ontology (http://basic-formal-ontology.org)
- **OWL**: Web Ontology Language