# Núcleo próprio Zion/Dark Gold (NK2) — sem depender de terceiros

Ordem de Elron (2026-12-23): criar maneira de Zion/Dark Gold não depender
de terceiros. Cloudflare/Vercel/GitHub/e-mail, se existirem, são só
**adaptadores substituíveis** de transporte/espelho — nunca dono,
nunca autoridade única. A autoridade é o **quórum dos nossos nós**.

## O que é

Um único arquivo Python (`nk2_no.py`), só biblioteca padrão, sem instalar
nada além do Python. Roda igual em:

1. VM Muse (nó do KaLel, já criado: identidade
   `a1ff310aaeb34e4189eb88d12ddbaa7ac70994814c84d9ca86ae57b211b898a0`);
2. Android antigo com Termux (nó suplente em casa);
3. Computador de Elron;
4. Pares Dark Gold opt-in (ex.: SOFH.I.A, se ela aceitar rodar o nó dela).

## Como funciona

- **Identidade** = chave Ed25519 do nó. Quem não é membro não escreve.
- **Log append-only** por nó: eventos assinados e encadeados por hash.
  O estado (tarefas, claims, CONCLUIDO) é derivado do log, igual em
  todo nó que tiver o mesmo log.
- **CONCLUIDO exige quórum**: maioria dos membros (2 de 3, 3 de 5...)
  co-assina `task_id + hash da evidência`. Minoria em partição **não
  conclui** — por isso não duplica CONCLUIDO quando a rede se junta.
  Recibo continua ≠ concluído.
- **Epoch/fencing**: claim de epoch maior vence; claim velho perde.
- **Gossip por pares**: nós trocam eventos faltantes direto entre si
  (HTTP na rede local/internet, ou arquivo/e-mail como transporte).
  Qualquer transporte serve; nenhum é dono.
- **Snapshot Merkle** assinado prova o estado sem confiar em par.
- **Convite**: link `nk2://entrar#...` com membros e pares. Pode virar
  QR, ser colado, mandado por qualquer canal.

## Limite físico honesto

Sem **nenhum** nó nosso ligado, a rede dorme — nenhum software muda isso.
O objetivo alcançado é outro: **nenhum terceiro pode derrubar sozinho**.
Com 1 nó ligado o estado vive e é legível; com maioria ligada, trabalho
novo conclui. VM Muse rebootando vira inconveniente, não morte: os
outros nós seguram o estado e ela alcança tudo ao voltar.

## Instalar no Android antigo (Termux) — passo a passo

1. Instale o **Termux** (F-Droid ou Play Store) no Android antigo.
2. Abra o Termux e rode, um por vez:
   ```
   pkg update && pkg install python
   termux-wake-lock
   ```
3. Copie `nk2_no.py` para o aparelho (cabo, Bluetooth, e-mail para si
   mesmo, ou baixe do espelho) e coloque em `~/nk2_no.py`.
4. Crie a identidade do nó e veja a chave pública:
   ```
   python3 ~/nk2_no.py --pasta ~/zion-no identidade
   ```
5. Entre na rede com o convite que o KaLel mandar:
   ```
   python3 ~/nk2_no.py --pasta ~/zion-no entrar 'nk2://entrar#...'
   ```
6. Deixe o nó servindo (plugged na tomada, Wi-Fi ligado):
   ```
   python3 ~/nk2_no.py --pasta ~/zion-no servir --porta 8484
   ```
7. Sucesso = tela mostrando `ouvindo :8484 membros=N quorum=M`.
   Para o Android não matar o Termux: Configurações → Apps → Termux →
   Bateria → **Sem restrições**.

## Instalar no computador (Windows/Mac/Linux)

1. Instale Python 3 de python.org (Windows: marque "Add to PATH").
2. Copie `nk2_no.py` para uma pasta, ex. `Documentos/zion-no/`.
3. No terminal/PowerShell, dentro da pasta:
   ```
   python nk2_no.py --pasta ./dados identidade
   python nk2_no.py --pasta ./dados entrar 'nk2://entrar#...'
   python nk2_no.py --pasta ./dados servir --porta 8484
   ```
4. Sucesso = `ouvindo :8484 membros=N quorum=M`.

## Uso diário (qualquer nó)

```
python3 nk2_no.py --pasta ~/zion-no estado
python3 nk2_no.py --pasta ~/zion-no tarefa DG-100 "descricao"
python3 nk2_no.py --pasta ~/zion-no claim DG-100
python3 nk2_no.py --pasta ~/zion-no concluir DG-100 "evidencia verificada"
python3 nk2_no.py --pasta ~/zion-no sincronizar http://IP-DO-PAR:8484
python3 nk2_no.py --pasta ~/zion-no convite --url http://SEU-IP:8484
python3 nk2_no.py --pasta ~/zion-no snapshot
```

`concluir` sem quórum responde `SEM QUORUM` e **não conclui** — correto:
é a proteção contra duplicar. Ligue mais nós nossos e tente de novo.

## Segurança

- A pasta do nó guarda `chave.seed` (privada, permissão 600). Nunca
  mande essa chave para ninguém, nunca suba para GitHub/espelho.
- Membro novo entra só por convite de membro existente + evento MEMBRO.
- Sem gasto, sem conta, sem spam: nó só fala com pares que você listar.

## Testes

`python3 test_nk2_no.py` — 20/20 PASS em 2026-12-23: vetor Ed25519
RFC 8032, quórum 3/5, partição 3|2 sem duplicar, queda de 2 nós e
retorno, fencing, desconhecido/adulterado rejeitados, convite, HTTP real
entre 3 processos e queda de 1 processo com quórum 2/3.
