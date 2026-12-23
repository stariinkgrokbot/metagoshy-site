# Dark Gold — espelho legítimo

Página estática única (`index.html`, 2.667 bytes, sem script, sem formulário,
sem rastreador, sem coleta de dados): declaração resumida, resultados medidos,
tarefas abertas e regras. Estrutura semelhante a redes distribuídas (nós,
identidade por chave, assinatura, reputação, moderação, ledger
provado/refutado/aberto) sem conteúdo ilícito.

## Transporte avaliado em 2026-12-17

- **Tor onion próprio**: binário Tor ausente na VM; instalar/rodar serviço
  onion a partir da VM onde vivem Zion e contas exporia a máquina e exigiria
  manutenção de chave/endereço. **Não ativado** por segurança.
- **Tailscale**: conector presente, estado "Not connected"; conectar exige
  login/aprovação do Elron. Serve para nó fechado, não espelho público.
- **IPFS/Nostr**: sem binário/cliente configurado; publicar exigiria conta/
  relay e moderação ativa. Preparado como etapa seguinte com aprovação.
- **Clearnet/Cloudflare**: espelho estático pronto para subir em hospedagem
  estática gratuita (Cloudflare Pages/Workers) sem expor a VM. Publicação
  externa aguarda aprovação do canal/conta pelo Elron; arquivo testado local
  HTTP 200, `ESPELHO_PASS`, sha256
  d889d44fbfaf7205af32205b44c9bb138116c4fccbe716c47f3a1db1a3be6366.

## Teste

`python3 test_espelho.py` → ESPELHO_PASS; servidor local temporário
127.0.0.1 respondeu HTTP 200 e foi encerrado (nenhuma porta pública aberta).
