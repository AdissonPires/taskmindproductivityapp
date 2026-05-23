# 🧠 TaskMind — Agente de Priorização de Tarefas

> Agente de IA que classifica suas tarefas por urgência e impacto, e gera um plano de ação priorizado em linguagem natural — rodando 100% local com Ollama.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0+-000000?logo=flask&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-llama3.2-ff6b35)
![Matriz de Eisenhower](https://img.shields.io/badge/Método-Eisenhower-6b21a8)
![License](https://img.shields.io/badge/license-MIT-green)

---

## 📸 Demo

```
============================================================
         TASKMIND — Agente de Priorização
         Modelo: llama3.2 via Ollama
============================================================

🦙 Modo OLLAMA — llama3.2 rodando localmente

[Tool: classificar_tarefas] → analisando urgência e impacto...
[Tool: priorizar_tarefas]  → gerando plano de ação...

============================================================
                     PLANO FINAL
============================================================

📋 PLANO DE AÇÃO — TaskMind
────────────────────────────────────────

1º · Responder e-mail da Angélica sobre o processo seletivo
   Urgência: alta  |  Impacto: alto
   Motivo: Tarefa crítica com prazo próximo e alto efeito no objetivo.
   ➡ AGORA

2º · Fazer commit novo no GitHub antes da entrevista
   Urgência: alta  |  Impacto: alto
   ➡ AGORA

3º · Assistir série na Netflix
   Urgência: baixa  |  Impacto: baixo
   ➡ ELIMINAR
```

---

## 🏗️ Arquitetura

```
index.html (interface web)
       │
       │  POST /priorizar  (JSON)
       ▼
   server.py  (Flask API)
       │
       ├── _classificar_*()  →  Tool 1: urgência + impacto + motivo
       └── _priorizar_*()    →  Tool 2: ordenação + plano de ação
                │
                ▼
         Ollama (llama3.2)        ← modo padrão, local e gratuito
         Mock (fallback)          ← se Ollama não estiver rodando
```

O agente executa duas **tools** em sequência — classificar e depois priorizar — tomando decisões autônomas com base na **Matriz de Eisenhower** (urgente × importante).

---

## ⚡ Tecnologias

| Tecnologia | Uso |
|---|---|
| **Python 3.11+** | Backend e lógica do agente |
| **Flask** | Servidor web e API REST |
| **Ollama + llama3.2** | LLM local, gratuito, sem API key |
| **HTML/CSS puro** | Interface web (sem frameworks) |
| **Matriz de Eisenhower** | Método de priorização |

---

## 🚀 Como rodar

### Pré-requisitos

- Python 3.11+
- [Ollama](https://ollama.com/download) instalado

### 1. Clone o repositório

```bash
git clone https://github.com/AdissonPires/taskmind.git
cd taskmind
```

### 2. Instale as dependências

```bash
pip install -r requirements.txt
```

### 3. Baixe o modelo de IA (só na primeira vez)

```bash
ollama pull llama3.2
```

> O Ollama sobe automaticamente no Windows após a instalação. Não é necessário rodar `ollama serve` manualmente.

### 4. Rode o TaskMind

```bash
python server.py
```

Acesse **http://localhost:5000** no navegador.

---

## 🖥️ Modos de operação

O agente detecta automaticamente o ambiente e escolhe o modo:

| Modo | Quando ativa | Comportamento |
|---|---|---|
| **🦙 Ollama** | Ollama rodando em `localhost:11434` | IA real com llama3.2 |
| **⚙️ Mock** | Ollama não detectado | Lógica por palavras-chave |

Para verificar se o Ollama está ativo, acesse `http://localhost:11434` — deve exibir `Ollama is running`.

---

## ⚙️ Configuração opcional

Crie um arquivo `.env` na raiz para personalizar:

```env
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

Troque `llama3.2` por qualquer modelo instalado no seu Ollama (ex: `mistral`, `gemma2`, `phi3`).

---

## 📁 Estrutura do projeto

```
taskmind/
├── agent.py          # Lógica do agente (tools, Ollama, mock)
├── server.py         # API Flask — conecta HTML ao agente
├── index.html        # Interface web completa
├── requirements.txt  # Dependências
├── .env.example      # Exemplo de configuração
└── README.md
```

---

## 🧠 Conceitos aplicados

- **Agente de IA** com duas tools executadas em sequência
- **Tool calling** — o agente decide qual ferramenta usar e quando
- **Matriz de Eisenhower** como base de priorização (urgente × importante)
- **Prompt engineering** para respostas estruturadas em português
- **LLM local com Ollama** — sem custo, sem API key, sem internet
- **Fallback automático** — degrada graciosamente para mock se necessário
- **API REST com Flask** — separação entre interface e lógica

---

## 🛣️ Próximos passos

- [ ] Integrar Claude API como opção alternativa ao Ollama
- [ ] Exportar plano de ação em PDF
- [ ] Adicionar histórico de sessões
- [ ] Deploy na nuvem (Render / Railway)
- [ ] Interface de arrastar e soltar tarefas

---

## 👨‍💻 Autor

**Adisson Pires** — Ciência da Computação · Belém, Pará  

[![GitHub](https://img.shields.io/badge/GitHub-AdissonPires-181717?logo=github)](https://github.com/AdissonPires)
