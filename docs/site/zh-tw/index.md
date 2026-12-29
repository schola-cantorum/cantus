---
layout: home

hero:
  name: Cantus
  text: 像複音音樂一樣組合 LLM agent
  tagline: 教學導向的框架，用 Tool 與 Memory 兩個 protocol 組出 agent harness。
  actions:
    - theme: brand
      text: 快速上手（模型 API）
      link: /zh-tw/quickstart-providers
    - theme: alt
      text: 快速上手（桌面版）
      link: /zh-tw/quickstart-desktop
    - theme: alt
      text: 快速上手（建置 Agent）
      link: /zh-tw/quickstart-agent
    - theme: alt
      text: 總覽
      link: /zh-tw/overview

features:
  - title: 兩個 protocol、一個迴圈
    details: Tool 是可呼叫的行為，Memory 持有狀態。Agent 用你的 tool 跑「讀取—行動—觀察」迴圈，每一步都記進 EventStream；Memory 預設由你自己的程式讀寫。
  - title: 本機或雲端模型
    details: 八個 provider 任你選：雲端的 OpenAI、Anthropic、Google、Groq、NVIDIA，或是自己電腦上的 Ollama、MLX（Apple Silicon）與 OpenAI 相容伺服器。
  - title: 服務化與觀測
    details: 用 cantus serve 把 registry 開成 HTTP，接上 LINE、Telegram、Discord 或 Google Chat，再用 cantus tui 儀表板即時看 session。
  - title: 為課堂而生
    details: 設計成讓學生寫一個 tool、換一個 provider、檢視 agent 做了什麼——用 script 或 notebook 都行。
---
