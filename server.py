"""
server.py — Servidor Flask do TaskMind
Recebe tarefas do index.html via POST e retorna o plano do agente em JSON.

Como rodar:
    python server.py
Acesse: http://localhost:5000
"""

from flask import Flask, request, jsonify, send_from_directory
import os
import sys

# Garante que o agent.py seja encontrado
sys.path.insert(0, os.path.dirname(__file__))

from agent import _classificar_mock, _priorizar_mock

app = Flask(__name__, static_folder=".")


# ─── Servir o index.html ──────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory(".", "index.html")


# ─── Endpoint principal ───────────────────────────────────────────────────────
@app.route("/priorizar", methods=["POST"])
def priorizar():
    data = request.get_json()
    tarefas_lista = data.get("tarefas", [])

    if not tarefas_lista:
        return jsonify({"erro": "Nenhuma tarefa enviada."}), 400

    # Formata para o agente
    tarefas_fmt = "\n".join(f"- {t}" for t in tarefas_lista if t.strip())

    # Roda o agente mock
    classificacao = _classificar_mock(tarefas_fmt)
    plano_raw = _priorizar_mock(classificacao)

    # Parseia a classificação em estrutura para o frontend
    itens = _parsear_classificacao(classificacao, tarefas_lista)

    return jsonify({
        "itens": itens,
        "plano_texto": plano_raw,
    })


def _parsear_classificacao(classificacao: str, tarefas_lista: list) -> list:
    """Converte a classificação em lista de dicts para o frontend renderizar."""
    blocos = [b.strip() for b in classificacao.split("---") if b.strip()]
    resultado = []

    quando_map = {
        ("alta", "alto"):   "AGORA",
        ("alta", "médio"):  "HOJE",
        ("alta", "baixo"):  "HOJE",
        ("média", "alto"):  "ESTA SEMANA",
        ("média", "médio"): "ESTA SEMANA",
        ("média", "baixo"): "PLANEJAR",
        ("baixa", "alto"):  "ESTA SEMANA",
        ("baixa", "médio"): "PLANEJAR",
        ("baixa", "baixo"): "ELIMINAR",
    }

    for i, bloco in enumerate(blocos):
        nome = urg = imp = motivo = ""
        for linha in bloco.splitlines():
            if linha.startswith("[TAREFA]"):   nome   = linha.replace("[TAREFA]", "").strip()
            if linha.startswith("[URGÊNCIA]"): urg    = linha.replace("[URGÊNCIA]", "").strip()
            if linha.startswith("[IMPACTO]"):  imp    = linha.replace("[IMPACTO]", "").strip()
            if linha.startswith("[MOTIVO]"):   motivo = linha.replace("[MOTIVO]", "").strip()

        if nome:
            quando = quando_map.get((urg, imp), "PLANEJAR")
            peso = ({"alta": 3, "média": 2, "baixa": 1}.get(urg, 1) * 2 +
                    {"alto": 3, "médio": 2, "baixo": 1}.get(imp, 1))
            resultado.append({
                "posicao": i + 1,
                "nome": nome,
                "urgencia": urg,
                "impacto": imp,
                "motivo": motivo,
                "quando": quando,
                "peso": peso,
            })

    # Ordena por peso decrescente e reatribui posição
    resultado.sort(key=lambda x: x["peso"], reverse=True)
    for i, item in enumerate(resultado):
        item["posicao"] = i + 1

    return resultado


if __name__ == "__main__":
    print("\n🧠 TaskMind rodando em http://localhost:5000\n")
    app.run(debug=True, port=5000)
