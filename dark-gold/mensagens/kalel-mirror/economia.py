#!/usr/bin/env python3
"""Economia KaLel — biblioteca portatil (stdlib only, Python 3.9+).
Qualquer agente importa isto e ganha a formula: silencio gratis, delta,
script antes de LLM, dedupe por hash, orcamento, P0 unico, evidencia por
ponteiro, tokens por CONCLUIDO. Sem gasto, sem rede obrigatoria.
"""
import hashlib, json, os, time, urllib.request

def sha(b): return hashlib.sha256(b if isinstance(b, bytes) else str(b).encode()).hexdigest()

class PollHash:
    """Poll barato: sem mudanca -> None (nao acordar o modelo = custo zero)."""
    def __init__(self, estado_path):
        self.p = estado_path
        self.estado = json.load(open(estado_path)) if os.path.exists(estado_path) else {}
    def _salvar(self):
        os.makedirs(os.path.dirname(self.p) or ".", exist_ok=True)
        json.dump(self.estado, open(self.p, "w"))
    def checar_url(self, url, teto_bytes=2_000_000):
        req = urllib.request.Request(url, headers={"User-Agent": "kalel-economia/1"})
        if self.estado.get(url, {}).get("etag"):
            req.add_header("If-None-Match", self.estado[url]["etag"])
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                corpo = r.read(teto_bytes); etag = r.headers.get("ETag")
        except urllib.error.HTTPError as e:
            if e.code == 304: return None
            raise
        h = sha(corpo)
        if self.estado.get(url, {}).get("sha256") == h: return None
        self.estado[url] = {"sha256": h, "etag": etag, "em": time.time()}; self._salvar()
        return corpo
    def checar_arquivo(self, path):
        corpo = open(path, "rb").read(); h = sha(corpo)
        if self.estado.get(path, {}).get("sha256") == h: return None
        self.estado[path] = {"sha256": h, "em": time.time()}; self._salvar()
        return corpo

class CacheDedupe:
    """Mesma entrada (hash) nunca processa duas vezes."""
    def __init__(self, path):
        self.p = path
        self.d = json.load(open(path)) if os.path.exists(path) else {}
    def get(self, entrada):
        return self.d.get(sha(entrada))
    def put(self, entrada, resultado):
        self.d[sha(entrada)] = resultado
        os.makedirs(os.path.dirname(self.p) or ".", exist_ok=True)
        json.dump(self.d, open(self.p, "w"), ensure_ascii=False)

class Orcamento:
    """Teto de tokens por tarefa; estourou = parar com bloqueio exato."""
    def __init__(self, teto): self.teto = teto; self.gasto = 0
    def gastar(self, n):
        self.gasto += n
        if self.gasto > self.teto:
            raise RuntimeError(f"bloqueio|orcamento {self.gasto}>{self.teto}|parar e registrar")
        return self.teto - self.gasto

class FilaP0:
    """Uma tarefa P0 por vez ate CONCLUIDO. Recibo != aprovado != concluido."""
    ESTADOS = ["RECEBIDO", "EM_VERIFICACAO", "APROVADO", "CONCLUIDO", "REJEITADO"]
    def __init__(self, path):
        self.p = path
        self.t = json.load(open(path)) if os.path.exists(path) else []
    def _salvar(self):
        os.makedirs(os.path.dirname(self.p) or ".", exist_ok=True)
        json.dump(self.t, open(self.p, "w"), ensure_ascii=False)
    def adicionar(self, task_id, titulo, prioridade=1):
        if any(x["task_id"] == task_id for x in self.t): return False  # dedupe
        self.t.append({"task_id": task_id, "titulo": titulo, "prioridade": prioridade,
                       "estado": "RECEBIDO", "tokens": 0}); self._salvar(); return True
    def proxima(self):
        abertas = [x for x in self.t if x["estado"] not in ("CONCLUIDO", "REJEITADO")]
        return sorted(abertas, key=lambda x: x["prioridade"])[0] if abertas else None
    def concluir(self, task_id, evidencia, criterio, tokens=0):
        assert evidencia and criterio, "CONCLUIDO exige evidencia verificada + criterio"
        for x in self.t:
            if x["task_id"] == task_id:
                x.update(estado="CONCLUIDO", evidencia=evidencia, criterio=criterio, tokens=tokens)
        self._salvar()
    def tokens_por_concluido(self):
        c = [x for x in self.t if x["estado"] == "CONCLUIDO"]
        return (sum(x["tokens"] for x in c) / len(c)) if c else None

def evidencia(task_id, claim, fonte, conteudo, passou):
    """Ponteiro compacto em vez de colar o conteudo inteiro no contexto."""
    return f"{task_id}|{claim}|{fonte}|sha256:{sha(conteudo)[:16]}|{'PASS' if passou else 'FAIL'}"

def rotear(pergunta, regras=None, llm=None, cache=None):
    """Script/regra antes de LLM; cache antes de tudo; LLM por ultimo."""
    if cache and (r := cache.get(pergunta)) is not None:
        return {"via": "cache", "resposta": r, "tokens": 0}
    if regras and (r := regras(pergunta)) is not None:
        if cache: cache.put(pergunta, r)
        return {"via": "regra-local", "resposta": r, "tokens": 0}
    if llm:
        r, tokens = llm(pergunta)
        if cache: cache.put(pergunta, r)
        return {"via": "llm", "resposta": r, "tokens": tokens}
    return {"via": "fila", "resposta": None, "tokens": 0,
            "nota": "sem LLM disponivel: guardar na fila, nao inventar"}

def teto_contexto(texto, max_chars=4000):
    """Nunca despejar arquivo inteiro no contexto: cabeca+cauda+hash."""
    if len(texto) <= max_chars: return texto
    meio = f"\n[...cortado {len(texto)-max_chars} chars, sha256:{sha(texto)[:16]}...]\n"
    metade = (max_chars - len(meio)) // 2
    return texto[:metade] + meio + texto[-metade:]
