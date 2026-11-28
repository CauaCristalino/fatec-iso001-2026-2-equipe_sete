# Simulador de substituição de páginas: FIFO × LRU

Esta é a evidência prática do seminário de **ISO001 – Sistemas Operacionais** (FATEC Mauá, Prof. Lucas Bonilha Henrique).

- **Squad:** Equipe Sete
- **Tema:** Gerenciamento de memória e substituição de páginas
- **Apresentação:** 28/11/2026

O simulador aplica os algoritmos **FIFO** e **LRU** a uma sequência de referências a páginas, usando um número fixo de quadros. A cada passo ele mostra o conteúdo dos quadros, se houve **falta de página** e qual página foi retirada (a **vítima**). Ao final, compara o total de faltas dos dois algoritmos.

---

## 1. Requisitos

- **Python 3.6 ou superior.** Para conferir, use `python --version` (no Linux/macOS pode ser `python3 --version`).
- **Nenhuma biblioteca externa.** O simulador usa só a biblioteca padrão (`argparse` e `collections`), então não precisa de `pip install`.
- Funciona em Windows, Linux e macOS.

## 2. Estrutura dos arquivos

```
seminario/
├── README.md                          ← este arquivo
├── simulador_paginas.py               ← o simulador
└── saidas/                            ← saídas geradas pela equipe (para conferência)
    ├── 01_fifo_x_lru_3_quadros.txt
    ├── 02_comparacao_quadros.txt
    └── 03_anomalia_belady.txt
```

## 3. Como executar

### 3.1 Baixar o projeto

Pelo Git:

```bash
git clone https://github.com/CauaCristalino/fatec-iso001-2026-2-equipe_sete.git
cd fatec-iso001-2026-2-equipe_sete/seminario
```

Todos os comandos abaixo devem ser executados dentro da pasta `seminario/`.

Também dá para extrair o arquivo `ISO001_EquipeSete_Memoria_Evidencias.zip` e abrir um terminal dentro da pasta extraída.

### 3.2 Experimento principal (o que aparece na apresentação)

Este comando roda a sequência clássica de 20 referências com 3 quadros:

```bash
python simulador_paginas.py
```

Ele é equivalente a:

```bash
python simulador_paginas.py --quadros 3 --refs "7 0 1 2 0 3 0 4 2 3 0 3 2 1 2 0 1 7 0 1"
```

A última linha da saída deve ser:

```
Resumo (3 quadros): FIFO = 15 faltas | LRU = 12 faltas
```

### 3.3 Comparar vários tamanhos de memória

Este comando mostra só o total de faltas, de 1 a 6 quadros:

```bash
python simulador_paginas.py --comparar 1 6
```

Saída esperada:

```
Quadros |  FIFO |   LRU
-------------------------
      1 |    20 |    20
      2 |    15 |    17
      3 |    15 |    12
      4 |    10 |     8
      5 |     9 |     7
      6 |     6 |     6
```

### 3.4 Reproduzir a anomalia de Belady

```bash
python simulador_paginas.py --refs "1 2 3 4 1 2 5 1 2 3 4 5" --comparar 3 4
```

Saída esperada:

```
Quadros |  FIFO |   LRU
-------------------------
      3 |     9 |    10
      4 |    10 |     8
```

Repare que o FIFO **piora** ao ganhar um quadro (9 → 10 faltas), enquanto o LRU melhora (10 → 8).

### 3.5 Usar a sua própria sequência

```bash
python simulador_paginas.py --refs "1 2 3 1 4 5 2 1" --quadros 4
```

### 3.6 Parâmetros

| Parâmetro | O que faz | Padrão |
| --- | --- | --- |
| `--refs "..."` | Sequência de páginas separadas por espaço, entre aspas | `7 0 1 2 0 3 0 4 2 3 0 3 2 1 2 0 1 7 0 1` |
| `--quadros N` | Número de quadros (espaços) da RAM | `3` |
| `--comparar MIN MAX` | Mostra só os totais de faltas para MIN até MAX quadros | não usado |
| `-h` | Mostra a ajuda | – |

## 4. Como ler a saída

```
Passo  Ref  Quadros          Resultado  Vítima
    6    3  2 3 1            FALTA      0
```

| Coluna | Significado |
| --- | --- |
| **Passo** | Posição na sequência de referências |
| **Ref** | Página que o programa pediu neste passo |
| **Quadros** | O que está na RAM depois do passo (`-` = quadro vazio) |
| **Resultado** | `FALTA` = a página não estava na RAM e foi buscada no disco; `acerto` = já estava na RAM |
| **Vítima** | Página retirada da RAM para abrir espaço (vazio quando havia quadro livre ou houve acerto) |

## 5. Resultados obtidos e interpretação

| Quadros | Faltas FIFO | Faltas LRU |
| --- | --- | --- |
| 2 | 15 (75%) | 17 (85%) |
| **3** | **15 (75%)** | **12 (60%)** |
| 4 | 10 (50%) | 8 (40%) |
| 5 | 9 (45%) | 7 (35%) |

- **Com 3 quadros, o LRU teve 3 faltas a menos (−20%).** A diferença começa no **passo 6**. O FIFO retira a página 0 por ela ser a mais antiga, embora seja a mais usada da sequência, e no passo 7 precisa buscá-la de novo. O LRU mantém a página 0 porque ela foi usada no passo 5.
- **A quantidade de memória pesa mais que o algoritmo.** De 3 para 4 quadros, o LRU cai de 12 para 8 faltas.
- **O LRU não vence sempre.** Com 2 quadros ele faz 17 faltas contra 15 do FIFO: com memória pequena demais, qualquer política degrada (thrashing).
- **Anomalia de Belady.** No FIFO, mais quadros podem gerar mais faltas (seção 3.4).

## 6. Como o simulador funciona

- **FIFO** (`fifo()`): guarda numa fila (`deque`) a ordem em que as páginas entraram. Quando a RAM está cheia, retira a página do início da fila, ou seja, a que chegou primeiro.
- **LRU** (`lru()`): guarda as páginas num `OrderedDict`. A cada acesso, a página vai para o fim (`move_to_end`). Quando a RAM está cheia, retira a do início, que é a usada há mais tempo.
- **Contagem de faltas:** toda referência a uma página que não está nos quadros conta como falta, incluindo as primeiras cargas com a RAM vazia (faltas obrigatórias).
- **Simplificações:** o simulador conta faltas, não mede tempo. Não modela disco, bit de modificação (*dirty bit*) nem a TLB, porque o objetivo é comparar as decisões dos algoritmos.

## 7. Referências

- BELADY, L. A. A study of replacement algorithms for a virtual-storage computer. *IBM Systems Journal*, v. 5, n. 2, p. 78-101, 1966.
- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. *Fundamentos de sistemas operacionais*. 9. ed. Rio de Janeiro: LTC, 2015. A sequência de referências usada vem desta obra.
- TANENBAUM, A. S.; BOS, H. *Sistemas operacionais modernos*. 4. ed. São Paulo: Pearson, 2016.

## 8. Equipe

Equipe Sete: Cauã Cesar Pereira Cristalino, Lucas Martins, Davi Martins, Vinicius Braga, Leonardo e Wallace.
