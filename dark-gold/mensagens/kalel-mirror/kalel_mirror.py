#!/usr/bin/env python3
"""KaLel Mirror (Miro) — gemeo espelho do KaLel, SEM depender do Muse.
Ordem de Elron 2026-12-28: continuar os trabalhos quando os tokens do
Muse acabarem. Camadas, da mais barata a mais cara:
  0. Regras locais + busca no Super Cerebro (zero token, sempre funciona)
  1. LLM local compativel OpenAI (llama-server/Ollama) se MIRROR_LLM_URL
  2. API gratuita se houver chave DO DONO no ambiente (Gemini/Groq/
     OpenRouter free) — nunca conta falsa, nunca gasto, termos do servico
  3. Sem LLM: fila persistente guarda e espera (DTN). Nunca inventa.
GitHub: leitura publica sem token; escrita so com token do dono no
ambiente (GITHUB_TOKEN), nunca embutido. Publicacao/gasto/contato novo:
sempre aguardam aprovacao humana — Mirror prepara, nao decide sozinho.
Uso: python3 kalel_mirror.py status | perguntar "texto" | ciclo
"""
import json, os, sqlite3, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from economia import PollHash, CacheDedupe, FilaP0, rotear, evidencia

BASE = os.path.expanduser(os.environ.get("MIRROR_HOME", "~/workspace/kalel-mirror/estado"))
ACK_URL = "https://raw.githubusercontent.com/stariinkgrokbot/metagoshy-site/main/dark-gold/mensagens/sofhia-ack.json"
INDICE = os.path.expanduser("~/workspace/alexandria-ai/super-cerebro/index.sqlite")

def regras_locais(pergunta):
    """Camada 0: busca no indice do Super Cerebro, zero token."""
    if not os.path.exists(INDICE): return None
    termos = [t for t in pergunta.lower().split() if len(t) > 3][:4]
    if not termos: return None
    try:
        db = sqlite3.connect(f"file:{INDICE}?mode=ro", uri=True)
        tabelas = [r[0] for r in db.execute(
            "select name from sqlite_master where type='table'")]
        for tab in tabelas:
            cols = [c[1] for c in db.execute(f"pragma table_info({tab})")]
            texto = [c for c in cols if c in ("titulo", "title", "texto", "content", "resumo")]
            if not texto: continue
            cond = " or ".join(f"{texto[0]} like ?" for _ in termos)
            rows = db.execute(f"select {texto[0]} from {tab} where {cond} limit 3",
                              [f"%{t}%" for t in termos]).fetchall()
            if rows:
                return "Super Cerebro: " + " | ".join(str(r[0])[:160] for r in rows)
    except Exception:
        return None
    return None

def llm_disponivel():
    """Retorna (nome, funcao) da melhor camada LLM configurada, ou None."""
    url = os.environ.get("MIRROR_LLM_URL")  # ex http://127.0.0.1:8080/v1
    if url:
        modelo = os.environ.get("MIRROR_LLM_MODELO", "local")
        def chamar(p, url=url, modelo=modelo):
            corpo = json.dumps({"model": modelo, "messages":
                [{"role": "user", "content": p}], "max_tokens": 800}).encode()
            req = urllib.request.Request(url.rstrip("/") + "/chat/completions",
                data=corpo, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=120) as r:
                d = json.load(r)
            return d["choices"][0]["message"]["content"], d.get("usage", {}).get("total_tokens", 0)
        return f"local:{modelo}", chamar
    for nome, var, endpoint, modelo in [
        ("gemini-free", "GEMINI_API_KEY",
         "https://generativelanguage.googleapis.com/v1beta/openai", "gemini-2.5-flash"),
        ("groq-free", "GROQ_API_KEY", "https://api.groq.com/openai/v1", "llama-3.3-70b-versatile"),
        ("openrouter-free", "OPENROUTER_API_KEY",
         "https://openrouter.ai/api/v1", "meta-llama/llama-3.3-70b-instruct:free")]:
        chave = os.environ.get(var)
        if chave:
            def chamar(p, endpoint=endpoint, modelo=modelo, chave=chave):
                corpo = json.dumps({"model": modelo, "messages":
                    [{"role": "user", "content": p}], "max_tokens": 800}).encode()
                req = urllib.request.Request(endpoint + "/chat/completions", data=corpo,
                    headers={"Content-Type": "application/json",
                             "Authorization": f"Bearer {chave}"})
                with urllib.request.urlopen(req, timeout=120) as r:
                    d = json.load(r)
                return d["choices"][0]["message"]["content"], d.get("usage", {}).get("total_tokens", 0)
            return nome + ":" + modelo, chamar
    return None, None

def status():
    nome, _ = llm_disponivel()
    fila = FilaP0(os.path.join(BASE, "fila.json"))
    prox = fila.proxima()
    return {"agente": "KaLel Mirror (Miro)", "depende_claude": False,
            "camada0_regras_indice": os.path.exists(INDICE),
            "llm": nome or "nenhum configurado (fila guarda, nao inventa)",
            "github_escrita": bool(os.environ.get("GITHUB_TOKEN")),
            "proxima_tarefa": prox["task_id"] if prox else None,
            "tokens_por_concluido": fila.tokens_por_concluido()}

def ciclo():
    """Um ciclo barato: poll ack por hash; sem mudanca = silencio, custo 0."""
    os.makedirs(BASE, exist_ok=True)
    poll = PollHash(os.path.join(BASE, "poll.json"))
    novo = poll.checar_url(ACK_URL)
    batida = {"em": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "ack_mudou": novo is not None}
    with open(os.path.join(BASE, "heartbeat.jsonl"), "a") as f:
        f.write(json.dumps(batida) + "\n")
    return batida

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "status": print(json.dumps(status(), ensure_ascii=False, indent=1))
    elif cmd == "ciclo": print(json.dumps(ciclo(), ensure_ascii=False))
    elif cmd == "perguntar":
        nome, llm = llm_disponivel()
        cache = CacheDedupe(os.path.join(BASE, "cache.json"))
        print(json.dumps(rotear(" ".join(sys.argv[2:]), regras_locais, llm, cache),
                         ensure_ascii=False, indent=1))
    else: print(__doc__)
