"""
TaskMind — Agente de classificação e priorização de tarefas
Construído com LangChain + Ollama (llama3.2) — 100% local e gratuito

Modos:
  OLLAMA (padrão): usa llama3.2 rodando localmente via Ollama
  MOCK (fallback): se o Ollama não estiver rodando, usa lógica local

Como rodar:
  1. Instale o Ollama: https://ollama.com/download
  2. Execute: ollama pull llama3.2
  3. Execute: ollama serve  (deixe rodando em segundo plano)
  4. Execute: python server.py
"""

import os
import requests as http_requests
from dotenv import load_dotenv

load_dotenv()

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")


def _ollama_disponivel() -> bool:
    """Verifica se o Ollama está rodando localmente."""
    try:
        r = http_requests.get(f"{OLLAMA_URL}/api/tags", timeout=2)
        return r.status_code == 200
    except Exception:
        return False


def _ollama_chat(prompt: str) -> str:
    """Chama o Ollama com o prompt e retorna a resposta."""
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
    }
    r = http_requests.post(f"{OLLAMA_URL}/api/generate", json=payload, timeout=60)
    r.raise_for_status()
    return r.json().get("response", "").strip()


USE_OLLAMA = _ollama_disponivel()

# ─── Mock: fallback sem Ollama ────────────────────────────────────────────────

URGENCIA_KEYWORDS = {
    "alta": ["entrevista", "responder", "e-mail", "email", "prazo", "hoje", "urgente", "commit", "pitch"],
    "baixa": ["netflix", "série", "serie", "lazer", "descanso"],
}
IMPACTO_KEYWORDS = {
    "alto": ["entrevista", "portfólio", "portfolio", "github", "commit", "pitch", "readme", "ibge", "dados"],
    "baixo": ["netflix", "série", "serie", "lazer"],
}

def _inferir(tarefa: str, keywords: dict, default: str) -> str:
    t = tarefa.lower()
    for nivel, palavras in keywords.items():
        if any(p in t for p in palavras):
            return nivel
    return default

def _classificar_mock(tarefas_raw: str) -> str:
    linhas = [l.strip().lstrip("-").strip() for l in tarefas_raw.strip().splitlines() if l.strip()]
    resultado = []
    for t in linhas:
        urg = _inferir(t, URGENCIA_KEYWORDS, "média")
        imp = _inferir(t, IMPACTO_KEYWORDS, "médio")
        motivos = {
            ("alta","alto"):   "Tarefa crítica com prazo próximo e alto efeito no objetivo.",
            ("alta","médio"):  "Precisa ser feita logo, mas tem impacto moderado.",
            ("alta","baixo"):  "Urgente porém pouco impacto — considere delegar.",
            ("média","alto"):  "Muito importante mas sem prazo imediato — agende.",
            ("média","médio"): "Prioridade moderada, pode ser planejada.",
            ("média","baixo"): "Pouco impacto e sem urgência — avalie se é necessária.",
            ("baixa","alto"):  "Alto impacto a longo prazo — reserve tempo estratégico.",
            ("baixa","médio"): "Pode ser feita quando houver espaço na agenda.",
            ("baixa","baixo"): "Baixa prioridade — elimine ou faça no tempo livre.",
        }
        motivo = motivos.get((urg, imp), "Tarefa de prioridade padrão.")
        resultado.append(
            f"[TAREFA] {t}\n[URGÊNCIA] {urg}\n[IMPACTO] {imp}\n[MOTIVO] {motivo}\n---"
        )
    return "\n".join(resultado)

def _priorizar_mock(classificacao: str) -> str:
    blocos = [b.strip() for b in classificacao.split("---") if b.strip()]
    tarefas = []
    for bloco in blocos:
        nome = urg = imp = motivo = ""
        for linha in bloco.splitlines():
            if linha.startswith("[TAREFA]"):   nome   = linha.replace("[TAREFA]","").strip()
            if linha.startswith("[URGÊNCIA]"): urg    = linha.replace("[URGÊNCIA]","").strip()
            if linha.startswith("[IMPACTO]"):  imp    = linha.replace("[IMPACTO]","").strip()
            if linha.startswith("[MOTIVO]"):   motivo = linha.replace("[MOTIVO]","").strip()
        if nome:
            peso = ({"alta":3,"média":2,"baixa":1}.get(urg,1) * 2 +
                    {"alto":3,"médio":2,"baixo":1}.get(imp,1))
            tarefas.append((nome, urg, imp, motivo, peso))

    tarefas.sort(key=lambda x: x[4], reverse=True)
    quando = {
        (True, True):   "AGORA",
        (True, False):  "HOJE",
        (False, True):  "ESTA SEMANA",
        (False, False): "ELIMINAR",
    }
    linhas = ["\n📋 PLANO DE AÇÃO — TaskMind\n" + "─"*40]
    for i, (nome, urg, imp, motivo, _) in enumerate(tarefas, 1):
        chave = (urg == "alta", imp == "alto")
        linhas.append(
            f"\n{i}º · {nome}\n"
            f"   Urgência: {urg}  |  Impacto: {imp}\n"
            f"   Motivo: {motivo}\n"
            f"   ➡ {quando[chave]}"
        )
    criticas = sum(1 for t in tarefas if t[1]=="alta" and t[2]=="alto")
    linhas.append(
        f"\n{'─'*40}\n📌 {len(tarefas)} tarefas · {criticas} crítica(s) para agora."
    )
    return "\n".join(linhas)


# ─── Ollama: classificação e priorização com IA local ────────────────────────

def _classificar_ollama(tarefas_raw: str) -> str:
    prompt = f"""Você é um especialista em gestão de tempo e produtividade. Responda APENAS em português brasileiro.

Analise cada tarefa abaixo e classifique por:
- URGÊNCIA: precisa ser feita logo? (alta / média / baixa)
- IMPACTO: qual o efeito no objetivo principal? (alto / médio / baixo)

Tarefas:
{tarefas_raw}

Responda EXATAMENTE neste formato para cada tarefa (sem texto extra):
[TAREFA] Nome da tarefa
[URGÊNCIA] alta/média/baixa
[IMPACTO] alto/médio/baixo
[MOTIVO] Uma frase explicando
---
"""
    return _ollama_chat(prompt)


def _priorizar_ollama(classificacao: str) -> str:
    prompt = f"""Você é um agente de produtividade inteligente. Responda APENAS em português brasileiro.

Com base nesta classificação de tarefas:
{classificacao}

Gere um PLANO DE AÇÃO ordenado do mais ao menos prioritário usando a matriz de Eisenhower.

Para cada tarefa inclua:
- Posição (1º, 2º, 3º...)
- Nome da tarefa
- Por que está nessa posição
- Quando fazer: AGORA / HOJE / ESTA SEMANA / PLANEJAR / ELIMINAR

Finalize com um resumo executivo de 2 frases.
"""
    return _ollama_chat(prompt)


# ─── Interface principal ──────────────────────────────────────────────────────

def rodar_agente(tarefas: list[str]) -> str:
    tarefas_fmt = "\n".join(f"- {t}" for t in tarefas)

    if USE_OLLAMA:
        print(f"🦙 Modo OLLAMA — {OLLAMA_MODEL} rodando localmente\n")
        print("[Tool: classificar_tarefas] → analisando com llama3.2...")
        classificacao = _classificar_ollama(tarefas_fmt)
        print("[Tool: priorizar_tarefas]  → gerando plano...\n")
        return _priorizar_ollama(classificacao)
    else:
        print("⚙️  Modo MOCK — Ollama não detectado em localhost:11434")
        print("    → Execute: ollama serve\n")
        classificacao = _classificar_mock(tarefas_fmt)
        return _priorizar_mock(classificacao)


# ─── Exemplo direto no terminal ───────────────────────────────────────────────

if __name__ == "__main__":
    minhas_tarefas = [
        "Estudar LangChain para a entrevista de segunda",
        "Responder e-mail da Angélica sobre o processo seletivo",
        "Fazer commit novo no GitHub antes da entrevista",
        "Assistir série na Netflix",
        "Preparar pitch de 30 segundos sobre meu portfólio",
    ]

    print("\n" + "="*60)
    print("         TASKMIND — Agente de Priorização")
    print(f"         Modelo: {OLLAMA_MODEL} via Ollama" if USE_OLLAMA else "         Modo: MOCK")
    print("="*60 + "\n")

    plano = rodar_agente(minhas_tarefas)

    print("\n" + "="*60)
    print("                PLANO FINAL")
    print("="*60)
    print(plano)
