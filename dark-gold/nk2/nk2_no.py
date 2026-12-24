#!/usr/bin/env python3
"""Nucleo proprio Zion/Dark Gold (NK2) — sem depender de terceiros.

Um unico arquivo, somente biblioteca padrao do Python 3.8+.
Roda igual na VM Muse, no Android (Termux), no computador de Elron
e em pares Dark Gold opt-in. Terceiro (Cloudflare/Vercel/GitHub/e-mail)
e so adaptador substituivel de transporte/espelho, nunca autoridade.

Modelo:
- Identidade = chave Ed25519 do no (implementacao pura, RFC 8032).
- Log append-only por no: eventos assinados, encadeados por hash (prev).
- Gossip/reconciliacao por pares: anti-entropia por conjunto de ids +
  raiz Merkle; qualquer transporte serve (HTTP direto, arquivo, e-mail).
- Autoridade sem servidor central: quorum de membros.
  CONCLUIDO exige co-assinaturas de maioria dos membros conhecidos
  (floor(n/2)+1) sobre task_id+hash da evidencia. Minoria em particao
  NAO conclui; logo nao duplica CONCLUIDO apos a fusao.
- Epoch/fencing: claim carrega epoch; epoch maior vence; claim velho
  (epoch menor que o maximo visto) e rejeitado na derivacao do estado.
- CONCLUIDO idempotente: unique por task_id na derivacao deterministica.
- Snapshot Merkle sobre ids ordenados: prova de estado sem confiar em par.
- Descoberta por convite: link nk2://entrar#<base64url> com membros e
  pares conhecidos (colar no app, mandar por qualquer canal, virar QR).

Limite fisico honesto: sem nenhum no nosso ligado, a rede dorme.
Objetivo: nenhum terceiro poder derrubar sozinho; basta 1 no nosso
ligado para o estado viver, maioria para concluir trabalho novo.
"""
import argparse, base64, hashlib, json, os, secrets, sys, time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# ---------------- Ed25519 puro (RFC 8032, coordenadas estendidas) ----------
_q = 2**255 - 19
_l = 2**252 + 27742317777372353535851937790883648493
_d = (-121665 * pow(121666, _q - 2, _q)) % _q
_I = pow(2, (_q - 1) // 4, _q)

def _H(m): return hashlib.sha512(m).digest()
def _inv(x): return pow(x, _q - 2, _q)

def _xrecover(y):
    xx = (y * y - 1) * _inv(_d * y * y + 1) % _q
    x = pow(xx, (_q + 3) // 8, _q)
    if (x * x - xx) % _q != 0: x = (x * _I) % _q
    if x % 2 != 0: x = _q - x
    return x

_By = 4 * _inv(5) % _q
_Bx = _xrecover(_By)
_B = (_Bx % _q, _By % _q, 1, _Bx * _By % _q)  # X,Y,Z,T

def _edwards(P, Q):
    X1, Y1, Z1, T1 = P; X2, Y2, Z2, T2 = Q
    A = (Y1 - X1) * (Y2 - X2) % _q
    Bv = (Y1 + X1) * (Y2 + X2) % _q
    C = 2 * _d * T1 * T2 % _q
    D = 2 * Z1 * Z2 % _q
    E, F, G, Hv = (Bv - A) % _q, (D - C) % _q, (D + C) % _q, (Bv + A) % _q
    return (E * F % _q, G * Hv % _q, F * G % _q, E * Hv % _q)

def _scalarmult(P, e):
    if e == 0: return (0, 1, 1, 0)
    Q = _scalarmult(P, e // 2)
    Q = _edwards(Q, Q)
    if e & 1: Q = _edwards(Q, P)
    return Q

def _encodepoint(P):
    X, Y, Z, _ = P
    zi = _inv(Z); x, y = X * zi % _q, Y * zi % _q
    bits = [(y >> i) & 1 for i in range(255)] + [x & 1]
    return bytes(sum(bits[i * 8 + j] << j for j in range(8)) for i in range(32))

def _decodeint(s): return int.from_bytes(s, 'little')
def _decodepoint(s):
    y = _decodeint(s) & (2**255 - 1)
    x = _xrecover(y)
    if x & 1 != (s[31] >> 7): x = _q - x
    return (x, y, 1, x * y % _q)

def _clamp(h):
    a = int.from_bytes(h[:32], 'little')
    a &= (1 << 254) - 8; a |= (1 << 254)
    return a

def ed_publickey(seed32):
    return _encodepoint(_scalarmult(_B, _clamp(_H(seed32))))

def ed_sign(seed32, msg):
    h = _H(seed32); a = _clamp(h)
    pk = _encodepoint(_scalarmult(_B, a))
    r = _decodeint(_H(h[32:] + msg)) % _l
    R = _encodepoint(_scalarmult(_B, r))
    S = (r + _decodeint(_H(R + pk + msg)) * a) % _l
    return R + S.to_bytes(32, 'little')

def ed_verify(pk, msg, sig):
    if len(pk) != 32 or len(sig) != 64: return False
    try:
        R = _decodepoint(sig[:32]); A = _decodepoint(pk)
        S = _decodeint(sig[32:])
        if S >= _l: return False
        h = _decodeint(_H(sig[:32] + pk + msg)) % _l
        return _encodepoint(_scalarmult(_B, S)) == _encodepoint(
            _edwards(R, _scalarmult(A, h)))
    except Exception:
        return False

# ---------------- Eventos NK2 ---------------------------------------------
def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=False).encode()

def sha(b): return hashlib.sha256(b).hexdigest()

TIPOS = {'TAREFA', 'CLAIM', 'CONCLUIDO', 'HEARTBEAT', 'MEMBRO', 'EPOCH'}

def evento_id(ev):
    base = {k: v for k, v in ev.items() if k not in ('id', 'sig')}
    return sha(canon(base))

def assinar_evento(seed, ev):
    ev = dict(ev); ev['id'] = evento_id(ev)
    ev['sig'] = ed_sign(seed, bytes.fromhex(ev['id'])).hex()
    return ev

def evento_valido(ev):
    try:
        if ev['tipo'] not in TIPOS: return False
        if evento_id(ev) != ev['id']: return False
        return ed_verify(bytes.fromhex(ev['no']),
                         bytes.fromhex(ev['id']),
                         bytes.fromhex(ev['sig']))
    except Exception:
        return False

def merkle_root(ids):
    if not ids: return sha(b'vazio')
    nivel = [sha(bytes.fromhex(i)) for i in sorted(ids)]
    while len(nivel) > 1:
        if len(nivel) % 2: nivel.append(nivel[-1])
        nivel = [sha(bytes.fromhex(nivel[i]) + bytes.fromhex(nivel[i + 1]))
                 for i in range(0, len(nivel), 2)]
    return nivel[0]

def msg_cosign(task_id, evidencia_hash):
    return canon({'cosign': 'CONCLUIDO', 'task_id': task_id,
                  'evidencia_hash': evidencia_hash})

# ---------------- No -------------------------------------------------------
class No:
    def __init__(self, pasta, nome='no'):
        self.pasta = pasta; os.makedirs(pasta, exist_ok=True)
        self.nome = nome
        kf = os.path.join(pasta, 'chave.seed')
        if os.path.exists(kf):
            self.seed = bytes.fromhex(open(kf).read().strip())
        else:
            self.seed = secrets.token_bytes(32)
            with open(kf, 'w') as f: f.write(self.seed.hex())
            os.chmod(kf, 0o600)
        self.pub = ed_publickey(self.seed).hex()
        self.logf = os.path.join(pasta, 'log.jsonl')
        self.eventos = {}          # id -> evento
        self.membros = {self.pub}  # pubkeys conhecidas (genesis/convite)
        self.pares = []            # urls http de pares
        self._carregar()

    def recarregar(self):
        """Rele o log do disco (CLI e servidor podem dividir a pasta)."""
        if os.path.exists(self.logf):
            for linha in open(self.logf):
                linha = linha.strip()
                if linha:
                    ev = json.loads(linha)
                    if ev['id'] not in self.eventos and evento_valido(ev):
                        self.eventos[ev['id']] = ev

    def _carregar(self):
        mf = os.path.join(self.pasta, 'membros.json')
        if os.path.exists(mf):
            d = json.load(open(mf))
            self.membros |= set(d.get('membros', []))
            self.pares = d.get('pares', [])
        if os.path.exists(self.logf):
            for linha in open(self.logf):
                linha = linha.strip()
                if linha:
                    ev = json.loads(linha)
                    if evento_valido(ev): self.eventos[ev['id']] = ev

    def salvar_membros(self):
        json.dump({'membros': sorted(self.membros), 'pares': self.pares},
                  open(os.path.join(self.pasta, 'membros.json'), 'w'))

    def quorum(self):
        return len(self.membros) // 2 + 1

    def _meu_seq_head(self):
        meus = [e for e in self.eventos.values() if e['no'] == self.pub]
        if not meus: return 0, '0' * 64
        ultimo = max(meus, key=lambda e: e['seq'])
        return ultimo['seq'] + 1, ultimo['id']

    def epoch_atual(self):
        eps = [e.get('epoch', 0) for e in self.eventos.values()]
        return max(eps) if eps else 0

    def emitir(self, tipo, task_id=None, payload=None, epoch=None):
        seq, prev = self._meu_seq_head()
        ev = {'v': 1, 'tipo': tipo, 'task_id': task_id, 'no': self.pub,
              'seq': seq, 'epoch': self.epoch_atual() if epoch is None else epoch,
              'ts': int(time.time()), 'payload': payload or {}, 'prev': prev}
        ev = assinar_evento(self.seed, ev)
        self.receber([ev])
        return ev

    def receber(self, eventos):
        """Aceita eventos validos de qualquer transporte. Idempotente."""
        novos = 0
        with open(self.logf, 'a') as f:
            for ev in eventos:
                if ev['id'] in self.eventos: continue
                if not evento_valido(ev): continue
                if ev['no'] not in self.membros and ev['tipo'] != 'MEMBRO':
                    continue  # desconhecido nao escreve; MEMBRO entra p/ quorum futuro
                self.eventos[ev['id']] = ev
                f.write(json.dumps(ev, ensure_ascii=False) + '\n')
                novos += 1
                if ev['tipo'] == 'MEMBRO':
                    self.membros.add(ev['payload']['pub']); self.salvar_membros()
        return novos

    # ----- estado derivado (deterministico, igual em todo no com mesmo log)
    def estado(self):
        tarefas, claims, concluidos, duplicados = {}, {}, {}, []
        max_epoch = self.epoch_atual()
        ordenados = sorted(self.eventos.values(),
                           key=lambda e: (e['ts'], e['id']))
        for ev in ordenados:
            t = ev['task_id']
            if ev['tipo'] == 'TAREFA' and t:
                tarefas.setdefault(t, {'descricao': ev['payload'].get('descricao', ''),
                                       'estado': 'ABERTA'})
            elif ev['tipo'] == 'CLAIM' and t:
                atual = claims.get(t)
                # fencing: epoch maior vence; empate = menor id (deterministico)
                if atual is None or ev['epoch'] > atual['epoch'] or (
                        ev['epoch'] == atual['epoch'] and ev['id'] < atual['id']):
                    claims[t] = ev
            elif ev['tipo'] == 'CONCLUIDO' and t:
                if t in concluidos:
                    duplicados.append(ev['id']); continue
                cos = ev['payload'].get('cosignatures', {})
                validas = 0
                for pub, sig in cos.items():
                    if pub in self.membros and ed_verify(
                            bytes.fromhex(pub),
                            msg_cosign(t, ev['payload'].get('evidencia_hash', '')),
                            bytes.fromhex(sig)):
                        validas += 1
                if validas >= self.quorum():
                    concluidos[t] = {'por': ev['no'], 'evento': ev['id'],
                                     'cosignatures': validas,
                                     'evidencia_hash': ev['payload'].get('evidencia_hash')}
                else:
                    duplicados.append(ev['id'])  # sem quorum: nao conclui
        for t in concluidos:
            if t in tarefas: tarefas[t]['estado'] = 'CONCLUIDO'
        return {'tarefas': tarefas, 'claims': {k: v['no'] for k, v in claims.items()},
                'concluidos': concluidos, 'rejeitados': duplicados,
                'epoch': max_epoch, 'eventos': len(self.eventos),
                'membros': len(self.membros), 'quorum': self.quorum(),
                'merkle': merkle_root(list(self.eventos))}

    def cosign(self, task_id, evidencia_hash):
        return ed_sign(self.seed, msg_cosign(task_id, evidencia_hash)).hex()

    def concluir(self, task_id, evidencia, pares_nos=()):
        """CONCLUIDO so com quorum: coleta co-assinaturas dos pares
        alcancaveis (objetos No locais ou via HTTP em concluir_http)."""
        eh = sha(canon(evidencia))
        cos = {self.pub: self.cosign(task_id, eh)}
        for p in pares_nos:
            if p.pub in self.membros:
                cos[p.pub] = p.cosign(task_id, eh)
        if len(cos) < self.quorum():
            return None  # sem quorum: dorme, nao conclui, nao duplica
        return self.emitir('CONCLUIDO', task_id,
                           {'evidencia_hash': eh, 'cosignatures': cos})

    # ----- gossip / reconciliacao por pares (anti-entropia)
    def heads(self):
        por_no = {}
        for e in self.eventos.values():
            por_no[e['no']] = max(por_no.get(e['no'], -1), e['seq'])
        return {'no': self.pub, 'merkle': merkle_root(list(self.eventos)),
                'total': len(self.eventos), 'por_no': por_no,
                'ids': sorted(self.eventos)}

    def sincronizar_com(self, outro):
        """Reconciliacao bidirecional direta (mesmo processo/transporte local)."""
        faltam_mim = [outro.eventos[i] for i in outro.eventos if i not in self.eventos]
        faltam_outro = [self.eventos[i] for i in self.eventos if i not in outro.eventos]
        a = self.receber(faltam_mim); b = outro.receber(faltam_outro)
        return a, b

    def snapshot(self):
        st = self.estado()
        snap = {'no': self.pub, 'ts': int(time.time()), 'merkle': st['merkle'],
                'eventos': st['eventos'], 'concluidos': sorted(st['concluidos'])}
        snap['sig'] = ed_sign(self.seed, canon(snap)).hex()
        json.dump(snap, open(os.path.join(self.pasta, 'snapshot.json'), 'w'), indent=1)
        return snap

    def convite(self, url=None):
        dados = {'rede': 'zion-dark-gold-nk2', 'membros': sorted(self.membros),
                 'pares': ([url] if url else []) + self.pares}
        b = base64.urlsafe_b64encode(canon(dados)).decode().rstrip('=')
        return 'nk2://entrar#' + b

    def aceitar_convite(self, link):
        b = link.split('#', 1)[1]
        dados = json.loads(base64.urlsafe_b64decode(b + '=' * (-len(b) % 4)))
        self.membros |= set(dados['membros'])
        for p in dados.get('pares', []):
            if p not in self.pares: self.pares.append(p)
        self.salvar_membros()
        return dados

# ---------------- Transporte HTTP direto entre nos (sem terceiro) ----------
def _http_json(url, dados=None, timeout=5):
    req = urllib.request.Request(
        url, data=canon(dados) if dados is not None else None,
        headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())

def sincronizar_http(no, url_par):
    heads = _http_json(url_par + '/heads')
    faltam = [i for i in heads['ids'] if i not in no.eventos]
    recebidos = 0
    if faltam:
        evs = _http_json(url_par + '/eventos', {'ids': faltam})['eventos']
        recebidos = no.receber(evs)
    enviar = [no.eventos[i] for i in no.eventos if i not in set(heads['ids'])]
    enviados = 0
    if enviar:
        enviados = _http_json(url_par + '/push', {'eventos': enviar})['aceitos']
    return recebidos, enviados

def concluir_http(no, task_id, evidencia, urls):
    eh = sha(canon(evidencia))
    cos = {no.pub: no.cosign(task_id, eh)}
    for u in urls:
        try:
            r = _http_json(u + '/cosign', {'task_id': task_id, 'evidencia_hash': eh})
            if r['no'] in no.membros: cos[r['no']] = r['sig']
        except Exception:
            pass  # par fora do ar: quorum decide
    if len(cos) < no.quorum(): return None
    return no.emitir('CONCLUIDO', task_id,
                     {'evidencia_hash': eh, 'cosignatures': cos})

def servir(no, porta):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def _json(self, obj):
            corpo = canon(obj)
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers(); self.wfile.write(corpo)
        def do_GET(self):
            no.recarregar()
            if self.path == '/heads': self._json(no.heads())
            elif self.path == '/saude':
                self._json({'ok': True, 'no': no.pub, 'estado': no.estado()})
            else: self.send_response(404); self.end_headers()
        def do_POST(self):
            no.recarregar()
            dados = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            if self.path == '/eventos':
                self._json({'eventos': [no.eventos[i] for i in dados['ids']
                                        if i in no.eventos]})
            elif self.path == '/push':
                self._json({'aceitos': no.receber(dados['eventos'])})
            elif self.path == '/cosign':
                self._json({'no': no.pub,
                            'sig': no.cosign(dados['task_id'], dados['evidencia_hash'])})
            else: self.send_response(404); self.end_headers()
    print(f'no {no.pub[:16]}... ouvindo :{porta} membros={len(no.membros)} quorum={no.quorum()}')
    ThreadingHTTPServer(('0.0.0.0', porta), H).serve_forever()

# ---------------- CLI ------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description='No proprio Zion/Dark Gold NK2')
    ap.add_argument('--pasta', default=os.path.expanduser('~/zion-no'))
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('identidade')
    p = sub.add_parser('convite'); p.add_argument('--url')
    p = sub.add_parser('entrar'); p.add_argument('link')
    p = sub.add_parser('servir'); p.add_argument('--porta', type=int, default=8484)
    p = sub.add_parser('sincronizar'); p.add_argument('url')
    p = sub.add_parser('tarefa'); p.add_argument('task_id'); p.add_argument('descricao')
    p = sub.add_parser('claim'); p.add_argument('task_id')
    p = sub.add_parser('concluir'); p.add_argument('task_id'); p.add_argument('evidencia')
    sub.add_parser('estado'); sub.add_parser('snapshot')
    a = ap.parse_args()
    no = No(a.pasta)
    if a.cmd == 'identidade': print(no.pub)
    elif a.cmd == 'convite': print(no.convite(a.url))
    elif a.cmd == 'entrar':
        no.aceitar_convite(a.link); print('membros:', len(no.membros), 'pares:', no.pares)
    elif a.cmd == 'servir': servir(no, a.porta)
    elif a.cmd == 'sincronizar': print('recebidos/enviados:', sincronizar_http(no, a.url))
    elif a.cmd == 'tarefa':
        print(no.emitir('TAREFA', a.task_id, {'descricao': a.descricao})['id'])
    elif a.cmd == 'claim': print(no.emitir('CLAIM', a.task_id)['id'])
    elif a.cmd == 'concluir':
        ev = concluir_http(no, a.task_id, {'evidencia': a.evidencia}, no.pares)
        print(ev['id'] if ev else 'SEM QUORUM: nao concluiu (rede dorme ou particao)')
    elif a.cmd == 'estado': print(json.dumps(no.estado(), indent=1, ensure_ascii=False))
    elif a.cmd == 'snapshot': print(json.dumps(no.snapshot(), indent=1))

if __name__ == '__main__':
    main()
