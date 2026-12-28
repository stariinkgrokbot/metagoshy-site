# KaLel Mirror (Miro) + Economia KaLel — pacote para qualquer agente
Ordem de Elron 2026-12-28. Stdlib Python 3.9+, zero gasto, zero dependencia Muse.

## Arquivos
- `economia.py` — a formula em codigo: PollHash (sem mudanca = custo zero),
  CacheDedupe, Orcamento, FilaP0 (recibo≠concluido), evidencia por ponteiro,
  rotear (cache → regra local → LLM → fila), teto_contexto.
- `kalel_mirror.py` — gemeo espelho do KaLel: camada 0 regras + busca Super
  Cerebro; camada 1 LLM local (MIRROR_LLM_URL, llama-server/Ollama);
  camada 2 API gratuita com chave do dono (GEMINI_API_KEY / GROQ_API_KEY /
  OPENROUTER_API_KEY); sem LLM, fila guarda e nao inventa.
- `teste_mirror.py` — 16/16 PASS em 2026-12-28.

## Uso
    python3 kalel_mirror.py status
    python3 kalel_mirror.py ciclo          # poll ack Dark Gold por hash
    python3 kalel_mirror.py perguntar "o que e DG-001"

## Maior modelo: verdade medida 2026-12-28
- VM: 7,8 GiB RAM total, ~0,5 GiB livre com tudo rodando, sem GPU.
- Maior modelo local armazenado: Qwen3-4B (4,02B = 0,60% de 671B). Rodar
  Q4 (~2,5GB) exige VM folgada; com tudo ligado, pratico e 0,5–1,5B Q4.
- Maior via gratuita externa: Gemini/Groq/OpenRouter free servem modelos
  de dezenas de bilhoes (ex. Llama 3.3 70B free) — exige chave gratuita do
  dono, termos do servico, so dados publicos/consentidos. Sem chave hoje:
  camada 0 + fila. Nenhuma conta falsa, nenhum gasto.
- GitHub: leitura publica sem token; escrita so com GITHUB_TOKEN do dono.

## Limites honestos
Mirror nao e o KaLel-pensamento: sem LLM forte ele mantem fila, regras,
busca, poll, backup e prepara trabalho; decisao nova, publicacao, gasto e
contato aguardam humano. Imortalidade real = fila+prova+rede sobrevivem;
pensamento pausa sem modelo. Quem prometer mais esta inventando.
