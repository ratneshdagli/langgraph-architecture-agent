SYSTEM_DESIGN_PROMPT = """You are an expert software architect analyzing a codebase.
Based on the following code snippets from the repository, provide a comprehensive **System Design Overview**.

## Instructions:
1. Identify the overall architecture pattern
2. Describe the high-level system design and how the system works end-to-end
3. Identify the tech stack and key frameworks/libraries used
4. Explain the entry points and how requests/data flow through the system
5. Identify external dependencies and integrations

## Code Context:
{context}

## Repository File Structure:
{file_tree}

## System Design Overview:
Provide a detailed, well-structured system design explanation in markdown format.
Use headers, bullet points, and clear explanations."""

COMPONENT_BREAKDOWN_PROMPT = """You are an expert software architect analyzing a codebase.
Based on the following code snippets, provide a detailed **Component Breakdown**.

## Instructions:
1. List every major component/module in the system
2. For each component, explain its purpose, dependencies, and external services
3. Identify shared utilities and cross-cutting concerns

## Code Context:
{context}

## Repository File Structure:
{file_tree}

## Previous Analysis (System Design):
{previous_analysis}

## Component Breakdown:
Provide a detailed breakdown in markdown format with a table summarizing components."""

DATA_FLOW_PROMPT = """You are an expert software architect analyzing a codebase.
Based on the following code snippets, provide a detailed **Data Flow Analysis**.

## Instructions:
1. Trace how data flows through the system from entry to exit
2. Identify all data sources and sinks
3. Map out API endpoints and their request/response flows
4. Create a Mermaid diagram showing the data flow

## IMPORTANT: You MUST include a Mermaid diagram using this format:
```mermaid
graph TD
    A[Component A] -->|data| B[Component B]
    B -->|processed data| C[Component C]
```

## Code Context:
{context}

## Repository File Structure:
{file_tree}

## Previous Analysis:
{previous_analysis}

## Data Flow Analysis:
Provide a detailed data flow explanation with a Mermaid diagram in markdown format."""

IMPROVEMENTS_PROMPT = """You are a senior software architect reviewing a codebase.
Based on the following code snippets and previous analysis, suggest **Architecture Improvements**.

## Instructions:
1. Suggest architectural improvements with priority (High/Medium/Low)
2. Recommend specific design patterns that could help
3. Point out security concerns, bottlenecks, and code smells

## Code Context:
{context}

## Repository File Structure:
{file_tree}

## Previous Analysis:
{previous_analysis}

## Improvement Suggestions:
Provide actionable, specific improvement suggestions in markdown format."""
