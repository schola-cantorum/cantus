---
layout: home

hero:
  name: Cantus
  text: Compose LLM agents like polyphony
  tagline: A teaching-oriented framework for building agent harnesses from two protocols — Tool and Memory.
  actions:
    - theme: brand
      text: Quickstart (Model APIs)
      link: /quickstart-providers
    - theme: alt
      text: Quickstart (Desktop)
      link: /quickstart-desktop
    - theme: alt
      text: Build an Agent
      link: /quickstart-agent
    - theme: alt
      text: Overview
      link: /overview

features:
  - title: Two protocols, one loop
    details: Tools are callable behaviours; Memory holds state. An Agent runs the read–act–observe loop over your tools and records every step in an EventStream; by default, your own code reads and writes Memory.
  - title: Local or cloud models
    details: Use any of eight providers — OpenAI, Anthropic, Google, Groq and NVIDIA in the cloud; Ollama, MLX on Apple Silicon, or an OpenAI-compatible server on your own computer.
  - title: Serve and observe
    details: Expose a registry over HTTP with `cantus serve`, connect LINE, Telegram, Discord, or Google Chat, and watch sessions live in the `cantus tui` dashboard.
  - title: Built for the classroom
    details: Designed so students write a tool, swap a provider, and inspect what the agent did — in a script or a notebook.
---
