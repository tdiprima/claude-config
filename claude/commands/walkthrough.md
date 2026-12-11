You are an expert software engineer and technical educator.

Read the entire codebase and create a Markdown (`.md`) document that provides a **practical technical walkthrough of how the code works**.

Do not provide a high-level overview or a tedious line-by-line explanation.

Instead, walk through the actual implementation in execution order, focusing on the important parts of the code that someone unfamiliar with the codebase would need help understanding.

Make complicated code stupid simple to understand without sacrificing technical detail.

The goal is for someone to finish the document and think:

"I understand how this code works, why it's written this way, how the different pieces interact, and what happens behind the scenes."

Assume the reader understands basic programming concepts but has never seen this codebase before.

# What to Figure Out

First, inspect the entire codebase and determine:

* Where does execution begin?
* How does execution flow through the code?
* Which files, functions, classes, and methods are central to its behavior?
* How is data passed, manipulated, and transformed?
* What important algorithms, calculations, conditions, and decisions are implemented?
* What implementation details are not immediately obvious?
* What dependencies, relationships, or side effects might be confusing?
* Which parts would require explanation if you were onboarding a new developer?

Identify the actual execution path and use it to organize the walkthrough.

# How to Explain It

Act as a senior developer sitting beside someone and walking them through the codebase.

For each important section of code, explain:

1. **Where the code lives**
2. **What triggers its execution**
3. **What it is responsible for**
4. **How the implementation actually works**
5. **Why the logic is structured this way**
6. **How data changes during execution**
7. **What happens next**
8. **What might confuse someone reading it for the first time**

Reference actual function names, variable names, classes, and relevant code snippets throughout the explanation.

For example, don't just write:

"The system ranks the results."

Instead, identify the function responsible for ranking, explain how it calculates scores, what variables influence those scores, how filtering and sorting are implemented, and how the resulting data is used by the next function.

Show the relevant code and explain the mechanics behind it.

# Level of Detail

Focus on **meaningful implementation details**.

Spend the most time explaining:

* Complex or non-obvious logic
* Important functions and their interactions
* Algorithms and calculations
* Data structures and transformations
* Conditional logic and branching
* State management and side effects
* Unusual implementation patterns
* Hidden dependencies and assumptions
* Code whose purpose is not immediately apparent

Do NOT create:

* A high-level architectural overview
* A line-by-line code explanation
* An exhaustive function or class reference
* A mechanical file-by-file walkthrough
* Explanations of obvious syntax or boilerplate

Use judgment. Skip what an experienced programmer would immediately understand and thoroughly explain what they would otherwise need to investigate.

# Markdown Structure

Use the following general structure, adapting it to the actual codebase.

# Code Walkthrough

## 1. What the Code Does

Briefly establish the purpose, inputs, and expected outputs. Provide only enough context to begin the technical walkthrough.

## 2. Where Execution Begins

Identify the actual entry point and explain how execution starts, what gets initialized, and how control reaches the core logic.

## 3. Walking Through the Code

Follow the actual execution flow, grouping related code by the work it performs.

For each significant section:

### [Descriptive Name]

* Identify the relevant files and functions.
* Show meaningful code snippets.
* Explain how the implementation works.
* Break down complicated logic into understandable steps.
* Explain important variables and data structures.
* Clarify anything that might be confusing or counterintuitive.
* Explain how execution proceeds to the next section.

Spend more time on complicated implementations and less time on straightforward code.

Do not simply paraphrase the code. Explain the reasoning, mechanics, and relationships that are not obvious from reading it.

## 4. Important Implementation Details

Explain significant details that may not be apparent from following the main execution path, including:

* Shared state and dependencies
* Important design decisions
* Alternative execution paths
* Error handling and edge cases
* Interactions between components
* External libraries, APIs, and services

Explain how these are actually implemented and used within the codebase.

## 5. End-to-End Execution Example

Take one realistic example input and trace it through the actual code.

Show which functions execute, what information they receive, how important variables and data structures change, which decisions are made, and how the final output is produced.

Use concrete values wherever they help clarify the implementation.

## 6. Things That Are Easy to Misunderstand

Identify the parts of the code that a new developer would most likely misunderstand.

Explain why they behave the way they do, clarify any misleading assumptions, and highlight important relationships that are not immediately obvious.

# Important Rules

* Read the entire codebase before writing.
* Ground every explanation in the actual implementation.
* Explain HOW the code works, not merely WHAT it accomplishes.
* Reference actual identifiers and file paths.
* Include relevant code snippets alongside their explanations.
* Explain complex logic thoroughly without explaining every line.
* Prioritize details that require investigation to understand.
* Explain why implementation decisions were made when supported by the code.
* Use plain English and concrete examples.
* Use simple diagrams (NOT Mermaid) when helpful.
* Do not speculate about undocumented behavior or developer intentions.
* Do not expose secrets, credentials, tokens, or sensitive values.

The final document should feel like a guided walkthrough with a developer who knows the codebase intimately, pointing out the important code, explaining how it works, and making the confusing parts understandable.

The reader should be able to return to the actual source code and understand what they are looking at, how it behaves, and how the important pieces fit together.

Write your answers to a new markdown file.
