# Documento de Apresentação - Simulador de Sistema de Gerência de Memória Paginada

## 📋 Índice

1. [Introdução](#introdução)
2. [Explicação do Projeto](#explicação-do-projeto)
3. [O que Cada Parte do Código Faz](#o-que-cada-parte-do-código-faz)
4. [Escolhas Técnicas](#escolhas-técnicas)
5. [Como o Sistema Funciona Internamente](#como-o-sistema-funciona-internamente)
6. [Como o Professor Pode Testar](#como-o-professor-pode-testar)
7. [Fluxo de Dados](#fluxo-de-dados)
8. [Padrões Arquiteturais Usados](#padrões-arquiteturais-usados)
9. [Estrutura do Projeto](#estrutura-do-projeto)
10. [Principais Desafios Enfrentados](#principais-desafios-enfrentados)
11. [Decisões de Design Justificadas](#decisões-de-design-justificadas)
12. [Possíveis Perguntas e Respostas](#possíveis-perguntas-e-respostas)

---

## Introdução

Este trabalho implementa um **simulador completo de sistema de gerência de memória paginada** para a disciplina de Sistemas Operacionais. O simulador demonstra os conceitos fundamentais de gerenciamento de memória virtual, incluindo tradução de endereços, paginação, TLB (Translation Lookaside Buffer), tabelas de páginas multinível e políticas de substituição de páginas.

O sistema foi desenvolvido em **Python** e simula o comportamento de uma MMU (Memory Management Unit) real, processando sequências de endereços virtuais e gerando relatórios detalhados sobre o funcionamento interno do sistema de memória.

---

## Explicação do Projeto

### O que é o Projeto?

O simulador recebe como entrada uma sequência de **endereços virtuais** (lidos de um arquivo) e produz como saída:

- **Endereços físicos** correspondentes após a tradução
- **Identificação do segmento** acessado (.text, .data, .bss, .stack)
- **Estatísticas de performance** (taxa de TLB hits/misses, page faults)
- **Estado interno** do sistema (conteúdo da TLB, tabela de páginas e memória física)

### Conceitos Implementados

1. **Paginação**: Divisão do espaço virtual em páginas de tamanho fixo
2. **TLB (Translation Lookaside Buffer)**: Cache de traduções para acelerar o acesso
3. **Tabela de Páginas Multinível**: Suporte a 1, 2 ou 3 níveis
4. **Política LRU**: Substituição de páginas usando Least Recently Used
5. **Política FIFO**: Substituição de entradas na TLB usando First In, First Out
6. **Segmentação**: Identificação de segmentos de memória (.text, .data, .bss, .stack)

### Configuração Padrão

- **Espaço virtual**: 2^16 = 65.536 endereços
- **Memória física**: 2^14 = 16.384 bytes
- **Tamanho da página**: 2^10 = 1.024 bytes
- **Número de frames**: 16 molduras físicas
- **TLB**: 2^3 = 8 entradas
- **Tabela de páginas**: 1 nível (configurável para 2 ou 3 níveis)

---

## O que Cada Parte do Código Faz

### 1. `main.py` - Programa Principal

**Responsabilidades:**

- Ponto de entrada do programa
- Carrega configuração do sistema
- Inicializa a MMU e o handler de I/O
- Processa argumentos da linha de comando
- Exibe informações de configuração e estatísticas

**Funções principais:**

- `load_default_config()`: Define parâmetros padrão do sistema
- `print_config_info()`: Exibe configuração na tela
- `show_test_files_menu()`: Lista arquivos de teste disponíveis

### 2. `src/config.py` - Configuração do Sistema

**Responsabilidades:**

- Armazena todos os parâmetros configuráveis
- Pré-calcula valores auxiliares (máscaras, shifts) para otimização
- Calcula índices para tabelas multinível
- Valida configuração do sistema

**Métodos importantes:**

- `set_parameters()`: Define parâmetros e calcula valores derivados
- `calculate_indices()`: Calcula índices para cada nível da tabela de páginas
- `get_page_number()` / `get_offset()`: Extrai componentes do endereço virtual usando operações de bits

**Otimização:** Usa operações de bits (shift, mask) em vez de divisão/módulo para melhor performance.

### 3. `src/mmu.py` - Memory Management Unit

**Responsabilidades:**

- Coordena todos os componentes do sistema (TLB, PageTable, PhysicalMemory, SegmentManager)
- Implementa o fluxo completo de tradução de endereços
- Gerencia page faults e substituição de páginas
- Coleta estatísticas do sistema

**Fluxo de tradução (`translate_address()`):**

1. Identifica o segmento do endereço virtual
2. Extrai número da página e offset
3. Consulta TLB (TLB hit → retorna frame)
4. Se TLB miss: consulta tabela de páginas
5. Se page fault: aloca frame (LRU se necessário)
6. Atualiza TLB e timestamps LRU
7. Retorna endereço físico

**Destaque:** Implementa invalidação correta de páginas antigas quando um frame é reutilizado via LRU.

### 4. `src/tlb.py` - Translation Lookaside Buffer

**Responsabilidades:**

- Implementa cache de traduções página→frame
- Política FIFO para substituição de entradas
- Mantém estatísticas de hits/misses

**Funcionalidades:**

- `lookup()`: Busca tradução na TLB
- `insert()`: Adiciona nova tradução (FIFO quando cheia)
- `remove_entry()`: Remove entrada específica (usado na invalidação LRU)

**Estratégia FIFO:** Usa lista simples do Python - primeiro elemento é o mais antigo, naturalmente implementa FIFO.

### 5. `src/page_table.py` - Tabela de Páginas Multinível

**Responsabilidades:**

- Implementa tabela de páginas com suporte a 1, 2 ou 3 níveis
- Mapeia páginas virtuais para frames físicos
- Gerencia criação sob demanda de tabelas de níveis inferiores

**Funcionalidades:**

- `lookup()`: Consulta frame físico para uma página virtual
- `insert_mapping()`: Insere novo mapeamento
- `invalidate_page()`: Invalida entrada da tabela
- `find_page_by_frame()`: Encontra página virtual mapeada para um frame (usado na invalidação LRU)

**Multinível:**

- **1 nível**: Array direto indexado por número da página
- **2 níveis**: Divide bits do número da página em 2 índices
- **3 níveis**: Divide bits do número da página em 3 índices

### 6. `src/physical_memory.py` - Memória Física e LRU

**Responsabilidades:**

- Gerencia frames da memória física
- Implementa política LRU para substituição
- Rastreia timestamps de acesso de cada frame

**Funcionalidades:**

- `allocate_frame()`: Aloca frame livre ou reutiliza via LRU
- `find_lru_frame()`: Encontra frame menos recentemente usado
- `touch_frame()`: Atualiza timestamp de acesso (chamado após cada tradução)

**Otimização LRU:** Usa array `frame_access_times` com timestamps globais. Complexidade O(n) para encontrar LRU, muito mais eficiente que varrer toda a tabela de páginas.

### 7. `src/segment_manager.py` - Gerenciador de Segmentos

**Responsabilidades:**

- Calcula limites de cada segmento (.text, .data, .bss, .stack)
- Identifica qual segmento um endereço virtual pertence
- Valida endereços virtuais

**Organização dos segmentos:**

- **.text**: Início do espaço virtual (código)
- **.data**: Após .text (dados inicializados)
- **.bss**: Após .data (dados não inicializados, calculado automaticamente)
- **.stack**: Final do espaço virtual (pilha, cresce para baixo)

### 8. `src/io_handler.py` - Entrada e Saída

**Responsabilidades:**

- Lê endereços virtuais de arquivo
- Gera endereços aleatórios para testes
- Escreve relatórios detalhados em arquivo de saída
- Processa sequências de endereços

**Formato de saída:**

1. Traduções de endereços (virtual → físico)
2. Estatísticas (TLB hits, page faults, taxas)
3. Conteúdo da TLB
4. Conteúdo da tabela de páginas
5. Conteúdo da memória física

### 9. `src/entries.py` - Estruturas de Dados

**Responsabilidades:**

- Define classes para entradas da tabela de páginas e TLB

**Classes:**

- `PageTableEntry`: Armazena frame físico e bit de validade
- `TLBEntry`: Armazena mapeamento página virtual → frame físico

---

## Escolhas Técnicas

### 1. Linguagem: Python

**Por quê?**

- **Simplicidade**: Facilita implementação e manutenção
- **Legibilidade**: Código mais fácil de entender e apresentar
- **Estruturas de dados**: Listas e dicionários facilitam implementação
- **Rapidez de desenvolvimento**: Permite focar na lógica do sistema

**Desvantagens aceitas:**

- Performance menor que C/C++, mas adequada para um simulador
- Não é linguagem de sistemas, mas suficiente para demonstração de conceitos

### 2. Arquitetura Modular

**Estrutura:**

- Cada componente em módulo separado (`tlb.py`, `page_table.py`, etc.)
- Separação clara de responsabilidades
- Facilita testes e manutenção

**Benefícios:**

- Código organizado e fácil de navegar
- Cada módulo pode ser testado independentemente
- Facilita extensões futuras

### 3. Operações de Bits para Performance

**Implementação:**

- Uso de shift (`>>`) e máscaras (`&`) em vez de divisão/módulo
- Exemplo: `page_number = address >> offset_bits` em vez de `address // page_size`

**Por quê?**

- **Performance**: Operações de bits são mais rápidas
- **Precisão**: Evita problemas de arredondamento
- **Realismo**: Simula melhor como hardware real funciona

### 4. LRU com Timestamps Globais

**Implementação:**

- Array `frame_access_times` rastreia último acesso de cada frame
- Contador global incrementado a cada acesso
- Complexidade O(n) para encontrar LRU

**Alternativas consideradas:**

- **Lista duplamente ligada**: Mais complexa, O(1) para encontrar LRU, mas overhead maior
- **Heap**: Complexidade O(log n), mas mais complexo de implementar

**Escolha:** Timestamps são mais simples e suficientes para o simulador.

### 5. TLB com FIFO Simples

**Implementação:**

- Lista Python simples
- Primeiro elemento = mais antigo (FIFO natural)

**Por quê?**

- **Simplicidade**: Implementação trivial
- **Adequado**: FIFO é política comum e suficiente para demonstração
- **Performance**: O(1) para inserção/remoção no início/fim

### 6. Tabela de Páginas Multinível com Criação Sob Demanda

**Implementação:**

- Tabelas de níveis inferiores criadas apenas quando necessário
- `None` indica tabela não criada ainda

**Benefícios:**

- **Eficiência de memória**: Não aloca tabelas desnecessárias
- **Realismo**: Simula comportamento real de sistemas operacionais
- **Flexibilidade**: Suporta 1, 2 ou 3 níveis configurável

### 7. Invalidação Correta na Substituição LRU

**Problema identificado:**

- Quando frame é reutilizado via LRU, página antiga não era invalidada
- Resultado: duas páginas virtuais apontando para mesmo frame físico

**Solução implementada:**

- `find_page_by_frame()`: Encontra página antiga mapeada para frame vítima
- Invalida entrada na tabela de páginas
- Remove entrada da TLB
- Depois mapeia nova página

**Por quê é importante:**

- **Correção**: Evita inconsistências no mapeamento
- **Realismo**: Simula comportamento correto de sistemas reais

---

## Como o Sistema Funciona Internamente

### Fluxo Completo de Tradução de Endereço

```
Endereço Virtual (ex: 5000)
    ↓
[SegmentManager] Identifica segmento (.data)
    ↓
[Config] Extrai página e offset:
    - page_number = 5000 >> 10 = 4
    - offset = 5000 & 0x3FF = 904
    ↓
[TLB] Consulta cache de traduções
    ├─ TLB Hit? → Retorna frame (ex: frame 7)
    │   └─ [PhysicalMemory] touch_frame(7) → Atualiza LRU
    │   └─ Calcula físico: frame * page_size + offset
    │   └─ Retorna endereço físico
    │
    └─ TLB Miss? → Consulta tabela de páginas
        ↓
        [PageTable] lookup(page_number)
        ├─ Page Table Hit? → Retorna frame (ex: frame 7)
        │   └─ [PhysicalMemory] touch_frame(7) → Atualiza LRU
        │   └─ [TLB] insert(page, frame) → Atualiza cache
        │   └─ Calcula físico e retorna
        │
        └─ Page Fault? → Aloca novo frame
            ↓
            [PhysicalMemory] allocate_frame()
            ├─ Frame livre disponível?
            │   └─ Aloca frame livre
            │   └─ touch_frame() → Atualiza timestamp
            │
            └─ Memória cheia? → LRU
                ↓
                [PhysicalMemory] find_lru_frame()
                └─ Encontra frame com menor timestamp
                ↓
                [MMU] Encontra página antiga mapeada para frame vítima
                ↓
                [PageTable] invalidate_page(página_antiga)
                ↓
                [TLB] remove_entry(página_antiga)
                ↓
            [PageTable] insert_mapping(nova_página, frame_vítima)
            ↓
            [TLB] insert(nova_página, frame_vítima)
            ↓
            Calcula endereço físico e retorna
```

### Gerenciamento de Memória Física

**Inicialização:**

- Todos os frames inicializados com `-1` (livres)
- Array `frame_access_times` inicializado com `0`
- Contador global `global_time = 0`

**Alocação:**

1. Verifica se há frame livre (`-1`)
2. Se não houver, encontra LRU usando `find_lru_frame()`
3. Se reutilizado, invalida página antiga
4. Atualiza timestamp com `touch_frame()`
5. Marca frame como ocupado (`frames[i] = 0`)

**Atualização LRU:**

- `touch_frame()` é chamado após **cada** tradução bem-sucedida
- Incrementa `global_time` e atualiza `frame_access_times[frame]`
- Garante que LRU reflete uso real

### Funcionamento da TLB

**Estrutura:**

- Lista de `TLBEntry` (página virtual → frame físico)
- Tamanho máximo: 8 entradas (configurável)

**Política FIFO:**

- Novas entradas adicionadas no final
- Quando cheia, remove primeira entrada (mais antiga)
- Ordem natural da lista implementa FIFO

**Atualização:**

- Inserção após TLB miss + Page Table hit
- Inserção após page fault
- Remoção quando página é invalidada (substituição LRU)

### Tabela de Páginas Multinível

**1 Nível:**

```
PageTable[page_number] → PageTableEntry(frame, valid)
```

**2 Níveis:**

```
PageTable[level1_index][level2_index] → PageTableEntry(frame, valid)
Onde:
  level1_index = page_number >> bits_level2
  level2_index = page_number & mask_level2
```

**3 Níveis:**

```
PageTable[level1_index][level2_index][level3_index] → PageTableEntry(frame, valid)
```

**Criação sob demanda:**

- Tabelas de níveis inferiores criadas apenas quando necessário
- `None` indica tabela não criada
- Reduz uso de memória significativamente

### Identificação de Segmentos

**Cálculo de limites:**

- `.text`: `[0, 2^text_bits - 1]`
- `.data`: `[text_end + 1, text_end + 2^data_bits]`
- `.stack`: `[virtual_size - 2^stack_bits, virtual_size - 1]`
- `.bss`: `[data_end + 1, stack_start - 1]` (calculado automaticamente)

**Identificação:**

- Verifica endereço contra limites de cada segmento
- Retorna nome do segmento ou `INVALID`

---

## Possíveis Perguntas e Respostas

### Perguntas sobre Funcionamento

**P: Como funciona a tradução de endereços virtuais para físicos?**

**R:** O processo segue esta ordem:

1. O endereço virtual é dividido em número da página e offset usando operações de bits
2. A TLB é consultada primeiro (cache rápido)
3. Se TLB miss, a tabela de páginas é consultada
4. Se page fault, um frame é alocado (livre ou via LRU)
5. O endereço físico é calculado: `frame_number * page_size + offset`

**P: Por que usar TLB?**

**R:** A TLB é um cache de traduções que evita acesso à tabela de páginas (que pode estar em memória). TLB hits são muito mais rápidos. Em nosso simulador, TLB hits não requerem consulta à tabela de páginas, melhorando performance significativamente.

**P: Como funciona o LRU?**

**R:** Cada frame tem um timestamp de último acesso. Quando a memória está cheia e precisa alocar novo frame, o sistema encontra o frame com menor timestamp (menos recentemente usado) e o reutiliza. O timestamp é atualizado toda vez que um frame é acessado (via `touch_frame()`).

**P: Por que invalidar a página antiga na substituição LRU?**

**R:** Quando um frame é reutilizado, a página virtual que estava mapeada para ele não é mais válida. Se não invalidarmos, teríamos inconsistência: duas páginas virtuais apontando para o mesmo frame físico. Isso causaria erros graves no sistema.

**P: Por que usar operações de bits em vez de divisão/módulo?**

**R:**

- **Performance**: Operações de bits são mais rápidas
- **Realismo**: Hardware real usa operações de bits
- **Precisão**: Evita problemas de arredondamento
- **Eficiência**: Shift e AND são operações muito rápidas

**P: Como funciona a tabela de páginas multinível?**

**R:** O número da página virtual é dividido em múltiplos índices:

- **1 nível**: Usa número da página diretamente como índice
- **2 níveis**: Divide bits em 2 índices (nível 1 e nível 2)
- **3 níveis**: Divide bits em 3 índices (nível 1, 2 e 3)

Tabelas de níveis inferiores são criadas sob demanda (apenas quando necessário), economizando memória.

**P: Por que LRU com timestamps e não lista duplamente ligada?**

**R:**

- **Simplicidade**: Implementação mais simples de entender e manter
- **Adequação**: Para 16 frames, O(n) é aceitável
- **Trade-off**: Lista ligada teria O(1) mas overhead maior e código mais complexo

Para um sistema real com muitos frames, lista ligada seria melhor, mas para o simulador, timestamps são suficientes.

### Perguntas sobre Design

**P: Por que separar em tantos módulos?**

**R:**

- **Organização**: Código mais organizado e fácil de navegar
- **Manutenção**: Fácil localizar e modificar código específico
- **Testes**: Cada módulo pode ser testado independentemente
- **Reutilização**: Componentes podem ser reutilizados

**P: Por que a MMU coordena tudo?**

**R:** A MMU atua como fachada (padrão Facade):

- **Interface simples**: Usuário só precisa chamar `translate_address()`
- **Encapsulamento**: Complexidade interna escondida
- **Controle**: MMU tem visão completa e garante consistência
- **Coordenação**: Sincroniza todos os componentes

**P: Por que criar tabelas multinível sob demanda?**

**R:**

- **Eficiência**: Não aloca memória desnecessária
- **Realismo**: Sistemas operacionais reais fazem isso
- **Escalabilidade**: Funciona bem mesmo com espaço virtual muito grande

**P: Por que FIFO na TLB e LRU na memória física?**

**R:**

- **TLB**: FIFO é mais simples e adequado para cache pequeno (8 entradas)
- **Memória física**: LRU é mais eficiente para substituição de páginas
- **Realismo**: Sistemas reais usam políticas diferentes para TLB e memória

### Perguntas sobre Testes

**P: Como validar que o sistema está funcionando corretamente?**

**R:**

1. **Casos básicos**: Verificar que traduções estão corretas
2. **Estatísticas**: Taxa de TLB hits deve ser alta em casos com repetição
3. **Consistência**: Nenhuma página deve apontar para frame inválido
4. **LRU**: Frames menos usados devem ser substituídos primeiro
5. **Casos extremos**: Sistema deve funcionar mesmo em thrashing

**P: O que observar nos resultados?**

**R:**

- **Taxa de TLB hits**: Ideal >80% em casos com repetição
- **Taxa de page faults**: Ideal <10% em casos normais
- **Consistência**: Verificar que não há inconsistências no mapeamento
- **Segmentos**: Verificar que segmentos são identificados corretamente

**P: Como testar o LRU?**

**R:**

- Acessar páginas em ordem específica
- Verificar que frames menos usados são substituídos primeiro
- Usar arquivo `test_validacao_lru.txt` que valida invalidação correta

### Perguntas sobre Desafios

**P: Qual foi o maior desafio?**

**R:** A invalidação correta na substituição LRU. Inicialmente, quando um frame era reutilizado, a página antiga não era invalidada, causando inconsistências. A solução envolveu implementar `find_page_by_frame()` e garantir que página antiga seja invalidada antes de mapear nova.

**P: Como foi resolvido o problema de invalidação?**

**R:**

1. `allocate_frame()` retorna se frame foi reutilizado
2. Se reutilizado, `find_page_by_frame()` encontra página antiga
3. Invalida entrada na tabela de páginas
4. Remove entrada da TLB
5. Depois mapeia nova página

**P: Por que a tabela multinível foi desafiadora?**

**R:** Implementar suporte genérico para 1, 2 e 3 níveis requer:

- Divisão correta de bits em índices
- Criação sob demanda de tabelas
- Lookup e inserção funcionando para todos os níveis
- Reconstrução do número da página a partir de índices

### Perguntas sobre Extensões

**P: Como adicionar nova política de substituição?**

**R:**

1. Criar nova classe (ex: `ClockReplacement`) em `physical_memory.py` ou módulo separado
2. Implementar métodos: `find_victim_frame()`, `touch_frame()`
3. Modificar `PhysicalMemory` para usar nova política
4. Manter interface compatível

**P: Como adicionar suporte a mais níveis na tabela de páginas?**

**R:**

1. Modificar `_calculate_multilevel_bits()` em `config.py`
2. Adicionar lógica em `page_table.py` para novo nível
3. Atualizar `calculate_indices()` para calcular índices do novo nível
4. Estender métodos `lookup()`, `insert_mapping()`, etc.

**P: Como melhorar a performance?**

**R:**

- Usar estruturas de dados mais eficientes (ex: dict para TLB lookup O(1))
- Implementar LRU com lista duplamente ligada (O(1) em vez de O(n))
- Cachear cálculos frequentes
- Otimizar operações de bits

---

## Conclusão

Este simulador demonstra de forma completa e didática os conceitos fundamentais de gerenciamento de memória paginada. A implementação modular, bem documentada e com casos de teste abrangentes permite compreender tanto o funcionamento teórico quanto prático de sistemas de memória virtual.

O projeto atende todos os requisitos da especificação e vai além, com tratamento correto de casos extremos, invalidação adequada na substituição LRU e suporte a tabelas multinível. A escolha de Python facilita a compreensão e apresentação, enquanto mantém a correção e eficiência necessárias para um simulador educacional.

---

**Desenvolvido para a disciplina de Sistemas Operacionais**
