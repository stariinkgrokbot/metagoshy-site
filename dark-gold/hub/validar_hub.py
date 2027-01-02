#!/usr/bin/env python3
"""Validador local do hub Dark Gold: oferta honesta, sem promessa.
Invariantes: só delivery_verification+ledger_reputation vendem (live);
demais sandbox/paused; DG-ONE cotação sem promessa US$1/reserva/resgate;
sem custódia de terceiros; receita/clientes declarados sem invenção.
Não publica, não cobra, não contata ninguém."""
import json, os, sys
BASE = os.path.dirname(os.path.abspath(__file__))
LIVE_OK = {"delivery_verification", "ledger_reputation"}

def load(name):
    with open(os.path.join(BASE, name), encoding="utf-8") as f:
        return json.load(f)

def validar(catalog=None, offer=None, terms=None):
    catalog = catalog if catalog is not None else load("catalog.json")
    offer = offer if offer is not None else load("offer.json")
    terms = terms if terms is not None else load("terms.json")
    erros, avisos = [], []
    live = {s["id"] for s in catalog.get("services", [])
            if str(s.get("status", "")).startswith("live")}
    if live != LIVE_OK:
        erros.append(f"servicos live {sorted(live)} != {sorted(LIVE_OK)}")
    for s in catalog.get("services", []):
        if s["id"] not in LIVE_OK and "paused" not in str(s.get("status", "")):
            erros.append(f"{s['id']}: nao-live sem paused: {s.get('status')}")
    txt = json.dumps([catalog, offer, terms], ensure_ascii=False).lower()
    for proibido in ("guaranteed income", "renda garantida", "risk-free profit"):
        if proibido in txt:
            erros.append(f"promessa proibida: {proibido}")
    if "no income promise" not in txt:
        erros.append("terms sem 'no income promise'")
    if "never holds" not in txt and "never_holds" not in txt and "custody_of_third_party_funds" not in txt:
        erros.append("sem declaracao de nao-custodia")
    one = [c for c in offer.get("capabilities", []) if c.get("id") == "one_quote"]
    if not one or "sem promessa" not in one[0].get("output", ""):
        erros.append("one_quote sem ressalva sem promessa US$1/reserva/resgate")
    demanda = catalog.get("viability", {}).get("demand_today", {})
    if demanda.get("paying_customers") not in (0, None) and not demanda.get("note"):
        erros.append("clientes pagantes sem nota de evidencia")
    if str(catalog.get("updated_at", ""))[:10] < "2026-12-26":
        avisos.append(f"catalog updated_at antigo: {catalog.get('updated_at')}")
    ev = offer.get("evidence_measured", {})
    if any("2026_12_20" in k for k in ev):
        avisos.append("evidence_measured datada 2026-12-20 (99 recibos) - atualizar antes de divulgar")
    return erros, avisos

if __name__ == "__main__":
    erros, avisos = validar()
    for a in avisos:
        print("AVISO", a)
    if erros:
        print("HUB_FAIL", erros); sys.exit(1)
    print(f"HUB_PASS live={sorted(LIVE_OK)} avisos={len(avisos)}")
