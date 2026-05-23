# 🧠 TaskMind — Agente de Priorização de Tarefas

Agente inteligente construído com **LangChain + Claude (Anthropic)** que classifica tarefas por urgência e impacto, e gera um plano de ação priorizado com justificativas em linguagem natural.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-0.2+-1C3C3C?logo=langchain)
![Anthropic](https://img.shields.io/badge/Claude_API-Anthropic-191919)

---

## Como funciona

```
Lista de tarefas (texto livre)
          ↓
  Tool: classificar_tarefas   ← urgência + impacto + motivo
          ↓
  Tool: priorizar_tarefas     ← ordem + quando fazer + resumo
          ↓
     Plano de ação estruturado
```

O agente decide autonomamente quais ferramentas usar e em que ordem — esse é o comportamento central de um agente de IA real.

---

## Instalação

```bash
git clone https://github.com/AdissonPires/taskmind.git
cd taskmind
pip install -r requirements.txt
cp .env.example .env
# adicione sua ANTHROPIC_API_KEY no .env
```

## Uso

```bash
python agent.py
```

Edite a lista `minhas_tarefas` no final do `agent.py` com suas tarefas reais.

---

## Conceitos aplicados

- **LangChain Agent** com `create_tool_calling_agent`
- **Tool calling** — o agente decide qual ferramenta usar
- **Matriz de Eisenhower** como base de priorização
- **Prompt engineering** para respostas estruturadas
- **Claude (Anthropic)** como LLM base

---

Desenvolvido por [Adisson Pires](https://github.com/AdissonPires)
