#!/usr/bin/env python3
import copy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validar_hub import validar, load

cat, off, ter = load("catalog.json"), load("offer.json"), load("terms.json")
erros, avisos = validar(cat, off, ter)
assert not erros, erros
# mutação: terceiro serviço live deve falhar
c2 = copy.deepcopy(cat); c2["services"][2]["status"] = "live_paid"
assert validar(c2, off, ter)[0], "live extra nao detectado"
# mutação: promessa de renda deve falhar
t2 = copy.deepcopy(ter); t2["nature"] += " guaranteed income"
assert validar(cat, off, t2)[0], "promessa nao detectada"
# mutação: one_quote sem ressalva deve falhar
o2 = copy.deepcopy(off)
for c in o2["capabilities"]:
    if c["id"] == "one_quote": c["output"] = "1 DG-ONE = US$1"
assert validar(cat, o2, ter)[0], "one_quote sem ressalva nao detectado"
print(f"TEST_HUB_PASS checks=4 avisos={len(avisos)}")
