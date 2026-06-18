# Pi Memory

This repository implements **Pi Memory**, a lightweight persistent memory system for a local coding agent.

The goal of this homework is to give the agent a way to remember useful information across sessions, retrieve relevant past memories, and inject them back into the prompt while keeping the system local, reproducible, and privacy-aware.

## Overview

Pi Memory provides a complete memory pipeline:

1. **Capture** useful context from the agent interaction.
2. **Store** memory records persistently in a local JSON-based store.
3. **Retrieve** relevant memories using a deterministic BM25 ranking method.
4. **Inject** selected memories into the agent prompt under a token budget.
5. **Filter private information** before saving or using memories.

The implementation is fully local and written in Python.

## Repository Structure

```text
.
├── benchmark/              # Benchmark script for evaluating memory retrieval
├── demo/                   # Demo examples and usage materials
├── fixtures/               # Test or benchmark fixtures
├── memory/                 # Main memory implementation
│   ├── bm25.py             # BM25 retrieval implementation
│   ├── store.py            # JSON memory store
│   ├── core.py             # Memory capture, retrieval, and injection logic
│   └── cli.py              # CLI entry point
├── pi-bridge/              # Pi bridge integration
├── tests/                  # Unit tests
├── AI_REVIEW.md            # Automated grading feedback
├── README.md               # Project documentation
├── REPORT.md               # Homework report
└── requirements.txt        # Python dependencies
```

## Features
### Local Persistent Memory

The memory system stores records locally instead of relying on an external database or cloud service.  
Each memory entry is saved into a JSON-based store, making the system easy to inspect, debug, and reproduce.

### Deduplication

To avoid storing the same memory repeatedly, the store uses a SHA-256 hash of the memory summary for deduplication.

### BM25 Retrieval

Relevant memories are retrieved using a deterministic BM25 search implementation.
This allows the agent to find useful past context based on the current query.

### Prompt Injection with Budget Control

Retrieved memories are injected into the agent context using a configurable token budget.
By default, the injection process keeps the memory block within a limited budget to avoid overloading the prompt.

### Privacy Filtering

The system includes privacy-aware processing to reduce the risk of saving or injecting sensitive information.
This helps make the memory mechanism safer for local agent usage.

## Installation

Clone the repository:  
```bash
git clone <your-repo-url>
cd hw4-pi-memory-hsin0616
```
Create and activate a virtual environment:  
```bash
python -m venv .venv
source .venv/bin/activate
```
Install dependencies:
```bash
pip install -r requirements.txt
```
## Running Tests
Run the test suite with:  
```bash
PYTHONPATH=. pytest -q
```
All tests should pass in a clean environment.

## Running the Memory CLI
The memory module can be executed through the CLI:
```bash
PYTHONPATH=. python -m memory.cli
```
Depending on the command format used by the bridge or demo, the CLI is responsible for calling the memory system and returning the result.
## Running with Pi

Run Pi from the repository root and set PYTHONPATH=. so the local memory package can be imported correctly:  
```bash
PYTHONPATH=. pi -e ./pi-bridge/extension.ts
```
The Pi bridge connects the local coding agent with the Python memory CLI.
## Benchmark

To run the benchmark:
```bash
PYTHONPATH=. python benchmark/run_benchmark.py
```
The benchmark is used to evaluate whether the memory retrieval system can correctly find useful memories from stored records.  
## Implementation Notes
### JSON Store

The memory store is implemented in `memory/store.py`.  
Main responsibilities:  
- Load existing memory records from disk.
- Persist new memory records to JSON.
- Deduplicate memories using SHA-256 hashing.
- Provide stored memories to the retrieval system.
### BM25 Search
The BM25 implementation is located in `memory/bm25.py`.  
Main responsibilities:  
- Tokenize queries and documents.
- Compute BM25 scores deterministically.
- Return ranked memory results.
### Core Memory Logic

The main memory pipeline is implemented in `memory/core.py`.  
Main responsibilities:  
- Capture memory candidates.
- Retrieve relevant memory records.
- Build an injected memory block.
- Respect the token budget during injection.
### CLI Interface

The command-line interface is implemented in `memory/cli.py`.  
Main responsibilities:  
- Receive requests from the Pi bridge.
- Call the memory core functions.
- Return structured output to the agent.
### Reproducibility
This project is designed to be reproducible in a clean environment.  
Recommended commands:  
```bash
pip install -r requirements.txt
PYTHONPATH=. pytest -q
PYTHONPATH=. python benchmark/run_benchmark.py
```
No `.env` file or private credential file should be committed to this repository.