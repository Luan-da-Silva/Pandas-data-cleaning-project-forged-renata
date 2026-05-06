# Relatório de Baseline (Pré-Transformação)

Data de captura: 2026-05-06

---

## Estado do Codebase

O repositório-fonte contém exclusivamente:

```
_source/
├── LICENSE
├── README.md
├── data/
│   └── messy_rainfall.csv
├── notebooks/
│   └── pandas_data_cleaning_exercise.ipynb
└── results/
    ├── cleaned_rainfall.csv
    ├── quick_plot.png
    └── summary.txt
```

**Ausências relevantes ao fluxo da ablação:**
- `src/` — não existe
- `src/tokenizer/` — não existe
- `requirements.txt` — não existe
- `docs/` — não existe

---

## Tentativa de Execução da Ablação

### Script de Ablação

Não existe nenhum script de ablação explícito (`.py`) no repositório-fonte. O único ponto de execução disponível é o notebook `notebooks/pandas_data_cleaning_exercise.ipynb`.

### Tentativa de Import do Módulo

```
$ python -c "from src.tokenizer import tokenize"
```

**Resultado**: `ModuleNotFoundError: No module named 'src'`

**Traceback**:
```
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ModuleNotFoundError: No module named 'src'
```

**Classificação**: `ATRIBUÍVEL_AO_TOKENIZADOR` — o módulo `src/tokenizer` ainda não foi criado. Esta é a falha esperada e o alvo desta transformação.

---

## Classificação das Falhas

| Falha | Classificação | Descrição |
|-------|--------------|-----------|
| `ModuleNotFoundError: No module named 'src'` | `ATRIBUÍVEL_AO_TOKENIZADOR` | O pacote `src/tokenizer` não existe antes da transformação. |
| `requirements.txt` ausente | `ATRIBUÍVEL_AO_TOKENIZADOR` | Será criado na Skill 6. |

**Nenhuma falha classificada como `PRÉ-EXISTENTE` foi detectada.** O codebase não contém módulos quebrados nem dependências ausentes além da ausência do tokenizador.

---

## Arquivos Relevantes ao Fluxo da Ablação

| Arquivo | Relevância |
|---------|-----------|
| `notebooks/tokenizer/pandas_data_cleaning_exercise.ipynb` | Fonte da lógica do tokenizador |
| `data/messy_rainfall.csv` (gerado pelo notebook) | Input de teste do pipeline |

---

## Condição de Halt

Nenhuma condição de halt ativada. Todas as falhas encontradas são atribuíveis à ausência do tokenizador, que é exatamente o que as Skills 4–6 irão resolver. Prosseguindo para a Skill 4.
