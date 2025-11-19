# Guia de Testes - Casos Básicos e Extremos

Este documento explica os diferentes arquivos de teste disponíveis e o que cada um testa no simulador de memória paginada.

## 📋 Índice de Arquivos de Teste
Para listar arquivos de teste
- `python main.py --list`

### Casos Básicos

#### 1. `test_basico_sequencial.txt`

**O que testa:** Acessos sequenciais a endereços.

- **Comportamento esperado:** Poucos page faults iniciais, depois TLB hits ao repetir os mesmos endereços.
- **Utilidade:** Testa o comportamento normal do sistema com padrão de acesso simples.

#### 2. `test_basico_repeticao.txt`

**O que testa:** Repetição de mesmos endereços.

- **Comportamento esperado:** Altíssima taxa de TLB hits (>90%) após os primeiros acessos.
- **Utilidade:** Valida a eficiência da TLB quando há muita localidade temporal.

#### 3. `test_basico_tlb_hits.txt`

**O que testa:** Muitos TLB hits com poucas páginas diferentes.

- **Comportamento esperado:** Taxa de TLB hits muito alta (>90%).
- **Utilidade:** Testa o caso ideal de uso da TLB.

---

### Casos Extremos

#### 4. `test_extremo_thrashing.txt` ⚠️

**O que testa:** **Thrashing** - Excesso de Page Faults.

- **Problema:** Acessa mais páginas únicas (30 páginas) do que frames disponíveis (16 frames).
- **Comportamento esperado:**
  - Taxa muito alta de page faults (>50%)
  - Muitos swaps de páginas
  - Sistema constantemente substituindo páginas na memória
- **Por que é extremo?** Quando temos mais páginas únicas do que frames, cada novo acesso causa um page fault e força a remoção de uma página. Isso é chamado de "thrashing" e é muito ineficiente.
- **Utilidade:** Testa como o LRU se comporta sob pressão extrema de memória.

#### 5. `test_extremo_circular.txt` ⚠️

**O que testa:** **Padrão Circular** - Pior caso para LRU.

- **Problema:** Acessa páginas em ciclo (0, 1, 2, ..., N, 0, 1, 2, ...) com N > número de frames.
- **Comportamento esperado:**
  - Cada ciclo completo causa N page faults (onde N > frames)
  - LRU não consegue aproveitar localidade temporal
- **Por que é extremo?** O LRU funciona bem quando há localidade temporal (acesso recente indica acesso futuro). Em padrão circular, sempre precisamos da página que acabamos de remover, tornando o LRU ineficaz.
- **Utilidade:** Testa o pior cenário possível para a política LRU.

#### 6. `test_extremo_tlb_thrashing.txt` ⚠️

**O que testa:** **TLB Thrashing** - Excesso de TLB Misses.

- **Problema:** Acessa muitas páginas diferentes (30) em sequência rápida, mas a TLB tem apenas 8 entradas.
- **Comportamento esperado:**
  - Taxa muito baixa de TLB hits (<30%)
  - Cada novo acesso após os primeiros 8 causa TLB miss
  - Muitas consultas à tabela de páginas
- **Por que é extremo?** Com TLB pequena e muitas páginas diferentes, a TLB se torna inútil. Cada acesso requer consulta à tabela de páginas, perdendo o benefício do cache.
- **Utilidade:** Testa a eficácia da TLB quando há pouca localidade espacial.

#### 7. `test_extremo_aleatorio.txt` ⚠️

**O que testa:** **Acessos Aleatórios e Esparsos** - Baixa Localidade Espacial.

- **Problema:** Endereços muito distantes uns dos outros, sem padrão previsível.
- **Comportamento esperado:**
  - Muitos page faults
  - Muitos TLB misses
  - Pouca eficiência do sistema
- **Por que é extremo?** Sistemas de memória virtual funcionam melhor com localidade espacial (endereços próximos são acessados juntos) e temporal (mesmos endereços são acessados repetidamente). Acessos aleatórios destroem essas otimizações.
- **Utilidade:** Testa comportamento do sistema sem localidade de referência.

#### 8. `test_extremo_limites_segmentos.txt`

**O que testa:** **Endereços nos Limites dos Segmentos**.

- **Problema:** Acessa endereços exatamente nos limites entre segmentos (.text, .data, .bss, .stack).
- **Comportamento esperado:**
  - Identificação correta dos segmentos
  - Verificação de que a lógica de segmentação funciona corretamente
- **Por que é extremo?** Testa casos-limite na lógica de identificação de segmentos.
- **Utilidade:** Valida a robustez do gerenciador de segmentos.

---

## 🔍 Como Usar os Testes

### Listar arquivos disponíveis:

```bash
python main.py --list
```

### Executar um teste específico:

```bash
python main.py input/test_extremo_thrashing.txt output/results_thrashing.txt
python main.py input/test_basico_tlb_hits.txt output/results_basico.txt
```

### Executar todos os testes:

```bash
# Casos básicos
python main.py input/test_basico_sequencial.txt output/test_basico_sequencial.txt
python main.py input/test_basico_repeticao.txt output/test_basico_repeticao.txt
python main.py input/test_basico_tlb_hits.txt output/test_basico_tlb_hits.txt

# Casos extremos
python main.py input/test_extremo_thrashing.txt output/test_extremo_thrashing.txt
python main.py input/test_extremo_circular.txt output/test_extremo_circular.txt
python main.py input/test_extremo_tlb_thrashing.txt output/test_extremo_tlb_thrashing.txt
python main.py input/test_extremo_aleatorio.txt output/test_extremo_aleatorio.txt
python main.py input/test_extremo_limites_segmentos.txt output/test_extremo_limites_segmentos.txt
```

---

## 📊 O que Observar nos Resultados

### Métricas Importantes:

1. **Taxa de Page Faults:**

   - **Ideal:** <10% (poucas páginas diferentes, boa localidade)
   - **Ruim:** >50% (thrashing, muitas páginas diferentes)

2. **Taxa de TLB Hits:**

   - **Ideal:** >80% (muita repetição de páginas)
   - **Ruim:** <30% (muitas páginas diferentes, TLB thrashing)

3. **Padrões de Acesso:**
   - **Sequencial:** Boa localidade espacial → Poucos page faults
   - **Repetitivo:** Boa localidade temporal → Muitos TLB hits
   - **Aleatório:** Sem localidade → Muitos page faults e TLB misses
   - **Circular:** Pior caso para LRU → Máximo de page faults

---

## 💡 Conceitos Chave

### Thrashing

Quando o sistema passa mais tempo fazendo swap de páginas do que executando trabalho útil. Ocorre quando há mais páginas ativas do que frames disponíveis.

### Localidade de Referência

- **Localidade Temporal:** Mesmos endereços são acessados repetidamente
- **Localidade Espacial:** Endereços próximos são acessados juntos

### TLB (Translation Lookaside Buffer)

Cache de traduções página→frame. Eficaz quando há poucas páginas diferentes sendo acessadas repetidamente.

### LRU (Least Recently Used)

Política de substituição que remove a página menos recentemente usada. Funciona bem com localidade temporal, mas falha em padrões circulares.

---

## 🎯 Objetivo dos Testes

Os casos extremos ajudam a:

1. Identificar limites do sistema
2. Validar políticas de substituição (LRU)
3. Testar eficiência da TLB
4. Verificar comportamento sob pressão de memória
5. Garantir robustez do código
