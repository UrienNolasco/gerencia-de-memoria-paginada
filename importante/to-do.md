# To-Do List - Sistema de Gerenciamento de Memória

## ⚠️ Correções Importantes Aplicadas

### Problema 1: LRU na PageTableEntry (Ineficiente)

**Solução**: LRU movido para `PhysicalMemory` com estrutura `frame_access_times`. MMU chama `touch_frame()` após cada tradução bem-sucedida. Muito mais eficiente (O(n) vs O(milhares)).

### Problema 2: Timestamps na TLBEntry (Desnecessário)

**Solução**: FIFO simples usando lista/deque. A ordem de inserção já implementa FIFO naturalmente. Sem necessidade de timestamps.

### Problema 3: Divisão/Módulo para Extrair Página/Offset

**Solução**: Usar operações de bits (shift e masking). Config pré-calcula máscaras e valores durante inicialização.

### Problema 4: Tabela de Páginas Multinível

**Solução**: Método `calculate_indices()` usando operações de bits para dividir número da página em índices parciais.

---

## Fase 1: Estruturas de Dados Básicas (Fundação)

### Classe Config (`src/config.py`)

- [x] Criar classe Config para armazenar parâmetros configuráveis
- [x] Implementar armazenamento do tamanho do espaço de endereços virtuais (em bits, 2^n)
- [x] Implementar armazenamento do tamanho da memória física (em bits, 2^n)
- [x] Implementar armazenamento do tamanho da página (em bits, 2^n)
- [x] Implementar armazenamento do número de entradas da TLB (em bits, 2^n)
- [x] Implementar armazenamento dos tamanhos dos segmentos (.text, .data, .stack, .bss)
- [x] Implementar armazenamento dos níveis da tabela de páginas (1, 2 ou 3)
- [x] **Pré-calcular valores para operações de bits**: número de bits do offset (n)
- [x] **Pré-calcular máscaras de bits**: máscara para offset, máscaras para índices de página
- [x] **Pré-calcular valores auxiliares**: número de bits por nível da tabela de páginas

### Classe PageTableEntry (`src/entries.py`)

- [x] Criar classe PageTableEntry para representar entrada da tabela de páginas
- [x] Implementar número do frame (moldura)
- [x] Implementar bit de validade
- [x] **NOTA**: LRU será gerenciado na PhysicalMemory, não aqui

### Classe TLBEntry (`src/entries.py`)

- [x] Criar classe TLBEntry para representar entrada da TLB
- [x] Implementar número da página virtual
- [x] Implementar número do frame
- [x] **NOTA**: FIFO será gerenciado na classe TLB usando lista/deque, sem timestamps

---

## Fase 2: Componentes de Memória

### Classe PhysicalMemory (`src/physical_memory.py`)

- [x] Criar classe PhysicalMemory para gerenciar memória física
- [x] Implementar vetor de frames (inicializado com -1)
- [x] **Implementar estrutura de dados para LRU**: `self.frame_access_times = [0] * num_frames`
- [x] Implementar contador de tempo global (para timestamps de acesso)
- [x] Implementar método `touch_frame(frame_number)` para atualizar timestamp de acesso do frame
- [x] Implementar método `allocate_frame()` que:
  - Verifica se há frame livre (valor -1)
  - Se memória cheia, encontra frame vítima usando LRU (menor valor em `frame_access_times`)
  - Atualiza `frame_access_times[frame_number]` com timestamp atual
  - Retorna número do frame alocado
- [x] **Otimização LRU**: Buscar frame com menor timestamp é O(n), muito mais eficiente que varrer tabela de páginas

### Classe PageTable (`src/page_table.py`)

- [x] Criar classe PageTable para implementar tabela de páginas
- [x] Implementar estrutura multinível (1, 2 ou 3 níveis) - **1 nível implementado**
- [x] **Implementar método `calculate_indices(page_number)` usando operações de bits** (necessário apenas para 2+ níveis):
  - Dividir número da página em índices parciais: [Índice Nível 1] [Índice Nível 2] ... [Offset]
  - Usar bitwise shift (`>>`) e masking (`&`) para extrair índices
  - Extrair offset: `offset = virtual_address & offset_mask`
  - Extrair número da página: `page_number = virtual_address >> n`
  - Para multinível, dividir page_number em índices par nível usando bits
- [x] Implementar método para inserir mapeamento
- [x] Implementar método para consultar mapeamento
- [x] Implementar inicialização com -1
- [x] Implementar suporte para tabela de 1 nível (prioridade)
- [x] Adicionar suporte para tabela de 2 níveis
- [x] Adicionar suporte para tabela de 3 níveis
- [x] **Importante**: NÃO usar divisão/módulo para extrair página e offset, usar operações de bits (já feito na Config)

### Classe TLB (`src/tlb.py`)

- [x] Criar classe TLB para implementar Translation Lookaside Buffer
- [x] **Implementar lista de entradas (tamanho configurável)**: usar `list` ou `collections.deque`
- [x] Implementar método para buscar tradução (buscar por número da página virtual)
- [x] **Implementar método para inserir tradução com FIFO simples**:
  - Quando TLB não estiver cheia: `self.entries.append(new_entry)`
  - Quando TLB estiver cheia: remover entrada mais antiga (primeiro elemento)
    - Com `list`: `self.entries.pop(0)` e `self.entries.append(new_entry)`
    - Com `deque` (opcional, mais eficiente): `self.entries.popleft()` e `self.entries.append(new_entry)`
- [x] Implementar contadores de hit/miss
- [x] **NOTA**: FIFO simples sem timestamps - a ordem de inserção na lista já implementa FIFO naturalmente

---

## Fase 3: Gerenciamento de Segmentos

### Classe SegmentManager (`src/segment_manager.py`)

- [x] Criar classe SegmentManager para gerenciar segmentos de memória
- [x] Implementar cálculo de limites de cada segmento (.text, .data, .bss, .stack)
- [x] Implementar método para identificar qual segmento um endereço pertence
- [x] Implementar validação se endereço está em região válida

---

## Fase 4: Motor Principal

### Classe MemoryManagementUnit - MMU (`src/mmu.py`)

- [x] Criar classe MMU para coordenar todos os componentes
- [x] Integrar TLB, PageTable, PhysicalMemory e SegmentManager
- [x] Implementar método principal: `translate_address(virtual_address)`
- [x] **Usar operações de bits para extrair página e offset** (não divisão/módulo)
- [x] Implementar identificação do segmento
- [x] Implementar consulta à TLB
- [x] Implementar consulta à tabela de páginas quando TLB miss
- [x] Implementar alocação de novo frame quando page fault
- [x] Implementar atualização da TLB
- [x] **CRÍTICO**: Após tradução bem-sucedida (seja via TLB ou Page Table), chamar `physical_memory.touch_frame(frame_number)` para atualizar timestamp de acesso
- [x] Implementar retorno do endereço físico
- [x] **Fluxo completo**: TLB hit → touch_frame → retornar físico
- [x] **Fluxo completo**: TLB miss → Page Table hit → touch_frame → atualizar TLB → retornar físico
- [x] **Fluxo completo**: TLB miss → Page Table miss → alocar frame → touch_frame → atualizar TLB → retornar físico

---

## Fase 5: Entrada/Saída

### Módulo InputOutput (`src/io_handler.py`)

- [x] Criar módulo InputOutput para gerenciar I/O
- [x] Implementar função para ler endereços virtuais do arquivo
- [x] Implementar função para gerar endereços aleatórios (para testes)
- [x] Implementar função para escrever resultados no arquivo de saída
- [x] Implementar escrita de: Endereço virtual → Segmento → Endereço físico
- [x] Implementar escrita de indicador de TLB hit/miss
- [x] Implementar escrita do conteúdo da tabela de páginas
- [x] Implementar escrita do conteúdo da memória física

---

## Fase 6: Programa Principal e Testes

### Arquivo Principal (`main.py`)

- [x] Criar arquivo main.py
- [x] Implementar carregamento de configurações
- [x] Implementar instanciação da MMU
- [x] Implementar processamento do arquivo de entrada
- [x] Implementar geração do arquivo de saída
- [x] Implementar exibição de estatísticas (taxa de hit TLB, page faults, etc.)

---

## Estrutura de Diretórios

- [x] Criar estrutura de diretórios do projeto
- [x] Criar diretório `src/`
- [x] Criar diretório `input/`
- [x] Criar arquivo `input/addresses.txt`
- [x] Criar diretório `output/`
- [x] Criar arquivo `output/results.txt`

---

## Dicas de Implementação

### Ordem de Implementação

- [x] Implementar primeiro com tabela de 1 nível
- [x] Depois adicionar suporte para 2 e 3 níveis

### Otimizações e Boas Práticas

#### Operações de Bits

- [x] **SEMPRE usar operações de bits** para extrair página e offset, NÃO usar divisão/módulo
- [x] Config deve pré-calcular máscaras e valores de bits durante inicialização
- [x] `offset = virtual_address & offset_mask`
- [x] `page_number = virtual_address >> n` (onde n é número de bits do offset)

#### LRU (Least Recently Used)

- [x] LRU deve ser gerenciado na `PhysicalMemory`, não na `PageTableEntry`
- [x] Usar `self.frame_access_times = [0] * num_frames` para rastrear acessos
- [x] MMU deve chamar `touch_frame()` após cada tradução bem-sucedida (implementado na MMU - linhas 100, 119, e via allocate_frame na linha 140)
- [x] `allocate_frame()` encontra vítima procurando menor valor em `frame_access_times` (O(n), muito mais eficiente)

#### FIFO da TLB

- [x] FIFO simples usando lista/deque, sem timestamps
- [x] Ordem de inserção na lista já implementa FIFO naturalmente
- [x] Quando cheio: remover primeiro elemento (`pop(0)` ou `popleft()`), adicionar novo no final (`append()`)

#### Tabela de Páginas Multinível

- [x] Método `calculate_indices()` é o coração da implementação multinível
- [x] Dividir número da página em índices parciais usando operações de bits
- [x] Cada nível usa uma parte dos bits do número da página
- [x] Definir número de bits por nível baseado no tamanho da página (ex: 1024 entradas por tabela)
