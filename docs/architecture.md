# VeilForge Architecture

## Overview

VeilForge is a modular command-line tool for testing LLMs.

## Layers

1. **Presentation Layer**
   - CLI (current)

2. **Orchestration Layer**
   - Campaign Manager
   - Result Aggregator

3. **Attack Engine**
   - Probe Library
   - Multi-prompt runners

4. **Network / Privacy Layer**
   - HTTP / SOCKS5 proxy support

5. **Connector Layer**
   - Ollama
   - Gemini
   - Dummy

6. **Reporting Layer**
   - JSON reports
   - HTML reports

## Design Principles

- Easy to extend (new probes and connectors)
- Clear separation of concerns
- Useful for both research and practical security testing
