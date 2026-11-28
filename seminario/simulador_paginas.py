"""
Simulador de substituição de páginas: FIFO x LRU
ISO001 – Sistemas Operacionais – FATEC Mauá – Equipe Sete

Uso:
    python simulador_paginas.py
    python simulador_paginas.py --quadros 4
    python simulador_paginas.py --refs "1 2 3 4 1 2 5 1 2 3 4 5" --quadros 3
"""
import argparse
from collections import OrderedDict, deque

REFS_PADRAO = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]


def fifo(refs, n_quadros):
    quadros = [None] * n_quadros
    fila = deque()                 # ordem de chegada (índices dos quadros)
    passos, faltas = [], 0
    for p in refs:
        if p in quadros:
            passos.append((p, list(quadros), False, None))
            continue
        faltas += 1
        if None in quadros:
            i = quadros.index(None)
            vitima = None
        else:
            i = fila.popleft()     # sai quem chegou primeiro
            vitima = quadros[i]
        quadros[i] = p
        fila.append(i)
        passos.append((p, list(quadros), True, vitima))
    return passos, faltas


def lru(refs, n_quadros):
    quadros = [None] * n_quadros
    uso = OrderedDict()            # página -> índice do quadro; fim = mais recente
    passos, faltas = [], 0
    for p in refs:
        if p in uso:
            uso.move_to_end(p)     # acerto: atualiza recência
            passos.append((p, list(quadros), False, None))
            continue
        faltas += 1
        if None in quadros:
            i = quadros.index(None)
            vitima = None
        else:
            vitima, i = uso.popitem(last=False)   # sai a menos recentemente usada
        quadros[i] = p
        uso[p] = i
        passos.append((p, list(quadros), True, vitima))
    return passos, faltas


def imprimir(nome, passos, faltas, total):
    print(f"\n=== {nome} ===")
    print(f"{'Passo':>5} {'Ref':>4}  {'Quadros':<16} {'Resultado':<10} Vítima")
    for k, (p, q, falta, v) in enumerate(passos, 1):
        qs = " ".join("-" if x is None else str(x) for x in q)
        print(f"{k:>5} {p:>4}  {qs:<16} {'FALTA' if falta else 'acerto':<10} {'' if v is None else v}")
    print(f"Faltas de página: {faltas}/{total}  (taxa = {faltas/total:.0%})")


def comparar(refs, inicio, fim):
    print(f"\nSequência ({len(refs)} referências): {' '.join(map(str, refs))}")
    print(f"{'Quadros':>7} | {'FIFO':>5} | {'LRU':>5}")
    print("-" * 25)
    for q in range(inicio, fim + 1):
        print(f"{q:>7} | {fifo(refs, q)[1]:>5} | {lru(refs, q)[1]:>5}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Simulador de substituição de páginas FIFO x LRU")
    ap.add_argument("--refs", default=" ".join(map(str, REFS_PADRAO)),
                    help="sequência de páginas separadas por espaço (entre aspas)")
    ap.add_argument("--quadros", type=int, default=3, help="número de quadros da RAM (padrão: 3)")
    ap.add_argument("--comparar", nargs=2, type=int, metavar=("MIN", "MAX"),
                    help="mostra só o total de faltas para MIN..MAX quadros")
    a = ap.parse_args()
    refs = [int(x) for x in a.refs.split()]
    if a.quadros < 1:
        ap.error("--quadros deve ser pelo menos 1")
    if a.comparar:
        comparar(refs, *a.comparar)
        raise SystemExit
    pf, ff = fifo(refs, a.quadros)
    pl, fl = lru(refs, a.quadros)
    imprimir("FIFO", pf, ff, len(refs))
    imprimir("LRU", pl, fl, len(refs))
    print(f"\nResumo ({a.quadros} quadros): FIFO = {ff} faltas | LRU = {fl} faltas")
