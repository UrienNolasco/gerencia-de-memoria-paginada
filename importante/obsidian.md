### Classe Config (src/config.py)
A classe armazena parâmetros e pré-calcula valores de bits.

#### Atributos principais:
- Parâmetros do sistema: tamanhos em bits (espaço virtual, memória física, página, TLB)
- Segmentos: tamanhos de .text, .data, .stack (.bss calculado depois)
- Níveis da tabela de páginas: 1, 2 ou 3

#### Pré-cálculos (otimização):
- Número de bits do offset: offset_bits = page_size_bits
- Número de bits do número da página: page_number_bits = virtual_address_bits - offset_bits
- Máscara para extrair offset: offset_mask = (1 << offset_bits) - 1
- Valores em unidades: page_size = 2^page_size_bits, num_frames = physical_memory_size // page_size

#### Métodos úteis:
- get_offset(virtual_address): extrai offset com & (bitwise AND)
- get_page_number(virtual_address): extrai número da página com >> (shift right)
- validate(): valida os parâmetros

### Por que operações de bits?
Em vez de divisão/módulo (page = addr // page_size, offset = addr % page_size), usamos:
- Offset: addr & offset_mask (AND)
- Página: addr >> offset_bits (shift right)
Isso é mais rápido e evita divisões.

### Arquivo src/entries.py
#### Classe PageTableEntry

Representa uma entrada da tabela de páginas (mapeia página virtual → frame físico).

**Atributos:**
- frame_number: número do frame físico (-1 indica entrada livre/inválida)
- valid: bit de validade (True = válida, False = inválida)

**Métodos principais:**
- __init__(frame_number=-1, valid=False): inicializa entrada (padrão: inválida)
- is_valid(): verifica se a entrada é válida
- invalidate(): invalida a entrada (útil para limpar)
- set_frame(frame_number): define o frame e marca como válida
- __repr__(): representação em string para debug

Importante: a lógica de LRU não está aqui; será gerenciada pela classe PhysicalMemory.

#### Classe TLBEntry
Representa uma entrada da TLB (cache de traduções).

**Atributos:**
- virtual_page_number: número da página virtual
- frame_number: número do frame físico correspondente

**Métodos principais:**
- __init__(virtual_page_number, frame_number): inicializa a entrada
- matches(virtual_page_number): verifica se corresponde a uma página virtual específica
- __repr__(): representação em string para debug

Importante: a política FIFO não está aqui; será gerenciada pela classe TLB usando uma lista/deque.


### Arquivo src/physical_memory.py

A classe PhysicalMemory gerencia a memória física e implementa a política LRU (Least Recently Used).
#### Componentes principais:
1. Vetor de frames (self.frames)
	- Inicializado com -1 (todos livres)
	- -1 = frame livre
	- Valor diferente de -1 = frame ocupado

2. Estrutura para LRU (self.frame_access_times)
	- Array que armazena o timestamp do último acesso a cada frame
	- Usado para encontrar o frame menos recentemente usado

3. Contador de tempo global (self.global_time)
	- Incrementado a cada acesso
	- Usado para marcar quando cada frame foi acessado

#### Métodos principais:
- touch_frame(frame_number)
	- Atualiza o timestamp de acesso de um frame
	- Chamado pela MMU após cada tradução bem-sucedida

- allocate_frame()
	- Verifica se há frame livre
	- Se cheio, encontra frame vítima usando LRU
	- Atualiza timestamp e marca frame como ocupado
	- Retorna o número do frame alocado

- find_lru_frame()
	- Encontra o frame com menor timestamp (menos recentemente usado)
	- Complexidade O(n), mais eficiente que varrer a tabela de páginas

- Métodos auxiliares:
	- is_frame_free(): verifica se um frame está livre
	- has_free_frame(): verifica se há algum frame livre
	- find_free_frame(): encontra o primeiro frame livre
	- free_frame(): libera um frame
	- get_frame_status(): retorna o status de um frame
	- get_all_frames(): retorna cópia do vetor de frames

---
## Como funciona o LRU:

1. Cada frame tem um timestamp de acesso inicializado com 0

2. Quando um frame é acessado, touch_frame() atualiza seu timestamp com global_time

3. Quando a memória está cheia e precisa substituir uma página:
	- Procura o frame com menor timestamp (menos recentemente usado)
	- Este frame é escolhido como vítima para substituição

Por que é eficiente:
- O(n): percorre o array de timestamps uma vez
- Evita varrer toda a tabela de páginas (poderia ser milhares de entradas)
- Simples de implementar e manter

---
### Arquivo src/page_table.py

A classe PageTable implementa a tabela de páginas de 1 nível para mapeamento virtual-físico.
#### Componentes principais:
1. Estrutura da tabela
	- Array de PageTableEntry indexado pelo número da página virtual
	- Todas as entradas inicializadas como inválidas (-1)
	- Suporte a 1 nível (preparado para 2 e 3)

2. Número de páginas virtuais
	- Calculado como: virtual_address_size // page_size
	- Cada página virtual pode mapear para um frame físico
#### Métodos principais:
- insert_mapping(virtual_page_number, frame_number)
- Insere um mapeamento de página virtual para frame físico
- Valida o número da página
- Marca a entrada como válida
- lookup(virtual_page_number)
- Consulta a tabela para encontrar o frame físico correspondente
- Retorna o número do frame se encontrado, None caso contrário (page fault)
- invalidate_page(virtual_page_number)
- Invalida uma entrada da tabela de páginas
- get_entry(virtual_page_number)
- Retorna a PageTableEntry correspondente
- Métodos auxiliares:
	- get_all_entries(): retorna informações sobre todas as entradas
	- get_table_contents(): retorna o conteúdo no formato para saída (-1 ou número do frame)

---
## Como funciona (tabela de 1 nível):
1. Inicialização
	- Cria um array de PageTableEntry com tamanho igual ao número de páginas virtuais
	- Todas as entradas começam inválidas (frame = -1, valid = False)

2. Inserção de mapeamento
       `table[page_number].set_frame(frame_number)`
	- Acesso direto usando o número da página como índice

3. Consulta de mapeamento
   `entry = table[page_number]`
   `if entry.is_valid():`
       `return entry.frame_number`
   `else:`
       `return None  # Page fault`

Por que é simples para 1 nível:
- Não precisa dividir o número da página em índices
- Acesso direto O(1)
- Preparado para expandir para 2 e 3 níveis

---
### Arquivo src/tlb.py

A classe TLB implementa o Translation Lookaside Buffer (cache de traduções) com política FIFO.

#### Componentes principais:

1. Lista de entradas
	- Lista simples do Python (tamanho configurável)
	- FIFO: primeiro elemento é o mais antigo
	- Ordem de inserção define a ordem de remoção

2. Contadores de estatísticas
	- hits: número de TLB hits
	- misses: número de TLB misses
	- Métodos para calcular taxa de hits/misses
#### Métodos principais:
- lookup(virtual_page_number)
- Busca tradução na TLB
- Retorna o número do frame físico se encontrado (hit)
- Retorna None se não encontrado (miss)
- Atualiza contadores de hits/misses
- insert(virtual_page_number, frame_number)
- Insere tradução na TLB com FIFO
- Se TLB cheia: remove entrada mais antiga (pop(0))
- Adiciona nova entrada no final (append())
- Remove duplicatas se existir entrada para a mesma página virtual
- Métodos auxiliares:
	- is_full(): verifica se TLB está cheia
	- get_hit_rate(): calcula taxa de hits (0.0 a 1.0)
	- get_miss_rate(): calcula taxa de misses (0.0 a 1.0)
	- get_statistics(): retorna dicionário com estatísticas
	- clear(): limpa todas as entradas
	- get_entries(): retorna lista de entradas
	- get_contents(): retorna conteúdo no formato para saída

---
## Como funciona o FIFO:

1. Inserção
	- Nova entrada vai para o final da lista (append())
	- A ordem de inserção é mantida naturalmente
2. Substituição (quando TLB cheia)
    
       if len(entries) >= max_size:
    
           entries.pop(0)  # Remove a mais antiga (primeiro elemento)
    
       entries.append(new_entry)  # Adiciona a nova no final
    
3. Busca
	- Percorre a lista procurando pelo número da página virtual
	- Se encontrada: TLB hit
	- Se não encontrada: TLB miss

Por que FIFO simples funciona:
- Não precisa de timestamps
- Ordem de inserção define a ordem de remoção
- Implementação direta com lista do Python
- Eficiente para tamanhos pequenos (TLB geralmente tem poucas entradas)

---
### Arquivo src/segment_manager.py

A classe SegmentManager gerencia os segmentos de memória virtual (.text, .data, .bss, .stack).
#### Componentes principais:
1. Organização dos segmentos:
	- .text: início do espaço virtual (código)
	- .data: após .text (dados inicializados)
	- .stack: final do espaço virtual (pilha, cresce para baixo)
	- .bss: espaço restante entre .data e .stack (dados não inicializados)

2. Cálculo de limites:
	- Calcula início e fim de cada segmento
	- .bss ocupa o espaço restante entre .data e .stack
	- Trata sobreposições (se houver, reduz .bss)
#### Métodos principais:
- get_segment(virtual_address): identifica o segmento do endereço
- is_valid_address(virtual_address): valida se o endereço está no espaço virtual válido
- is_in_segment(virtual_address, segment_name): verifica se o endereço está em um segmento específico
- get_segment_info(segment_name): retorna informações sobre um segmento (start, end, size)
- get_all_segments_info(): retorna informações sobre todos os segmentos


### Arquivo src/mmu.py

A classe MemoryManagementUnit coordena os componentes do sistema de memória.

#### Componentes integrados
1. TLB: cache de traduções
2. PageTable: tabela de páginas (1 nível)
3. PhysicalMemory: memória física com LRU
4. SegmentManager: gerenciamento de segmentos

#### Método principal

- translate_address(virtual_address): traduz endereço virtual em físico
- Identifica o segmento
- Extrai página e offset com operações de bits (sem divisão/módulo)
- Consulta TLB primeiro
- Se TLB miss, consulta Page Table
- Se Page Table miss, aloca novo frame
- Atualiza TLB com a tradução
- Chama touch_frame() após cada tradução bem-sucedida
- Retorna dicionário com informações da tradução
#### Fluxos implementados

1. TLB hit
	- touch_frame() → retorna físico
2. TLB miss → Page Table hit
	- touch_frame() → atualiza TLB → retorna físico
3. TLB miss → Page Table miss (page fault)
	- allocate_frame() (chama touch_frame()) → insere na Page Table → atualiza TLB → retorna físico

#### Métodos auxiliares
- get_statistics(): estatísticas (TLB hits/misses, page faults, etc.)
- get_tlb_contents(): conteúdo da TLB
- get_page_table_contents(): conteúdo da tabela de páginas
- get_physical_memory_contents(): conteúdo da memória física


### Arquivo src/io_handler.py

A classe IOHandler gerencia a entrada e saída de dados do simulador.

#### Funcionalidades principais
1. Leitura de endereços virtuais
	- read_addresses_from_file(file_path): lê endereços de um arquivo
	- Suporta comentários (linhas começando com #)
	- Ignora linhas vazias
	- Tratamento de erros (arquivo não encontrado, linhas inválidas)

2. Geração de endereços aleatórios
	- generate_random_addresses(num_addresses, min_address, max_address): gera endereços aleatórios para testes

3. Escrita de resultados
	- write_results_to_file(file_path, translations): escreve resultados formatados no arquivo de saída
	- Conforme a especificação do trabalho

#### Formato da saída:
O arquivo de saída contém 5 seções:
1. Seção 1: Traduções de endereços virtuais
	- Tabela com: Endereço Virtual, Segmento, Endereço Físico, Página, Frame, Offset, TLB Hit, Page Fault

2. Seção 2: Estatísticas
	- Total de traduções, page faults, taxa de page faults
	- Estatísticas da TLB (hits, misses, taxas)
	- Estatísticas da memória física (frames livres/usados)
	- Estatísticas da tabela de páginas (entradas válidas)

3. Seção 3: Conteúdo da TLB
	- Lista de todas as entradas ativas na TLB

4. Seção 4: Conteúdo da Tabela de Páginas
	- Todas as entradas da tabela de páginas (formato tabular)
	- Valores -1 indicam entradas livres/inválidas

5. Seção 5: Conteúdo da Memória Física
	- Todos os frames da memória física (formato tabular)
	- Valores -1 indicam frames livres
#### Métodos auxiliares:
- process_addresses(addresses): processa lista de endereços através da MMU
- process_file(input_file, output_file): processa arquivo completo (lê → processa → escreve)
- Exibe estatísticas no console após o processamento


## input/addresses.txt

O arquivo contém endereços virtuais de exemplo para testar o simulador.
### Características do arquivo:

1. Endereços em todos os segmentos:
	- .text: 0, 1024, 2048, 3072, 4095
	- .data: 4096, 5120, 6143
	- .bss: 8192, 16384, 32768, 49152
	- .stack: 65535, 65024, 64512, etc.

2. Endereços repetidos para testar a TLB:
	- Repetições em .text: 0, 1024, 2048
	- Repetições em .data: 4096, 5120
	- Repetições em .bss: 8192, 16384
	- Repetições em .stack: 65535, 65024

3. Sequências de endereços para testar page faults:
	- Sequência: 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000

4. Endereços nos limites dos segmentos:
	- Limites entre segmentos (4095, 4096, 6143, 6144, etc.)
	- Limites do espaço virtual (65534, 65535)

5. Total de endereços: aproximadamente 80 endereços.
---
## Por que parecem iguais (no início)

1. Página 0 → Frame 0
	- Endereço virtual 0 = página 0, offset 0
	- Frame alocado: 0 (primeiro frame livre)
	- Endereço físico = 0 × 1024 + 0 = 0
	- Coincidência: virtual 0 → físico 0

2. Página 1 → Frame 1
	- Endereço virtual 1024 = página 1, offset 0
	- Frame alocado: 1 (segundo frame livre)
	- Endereço físico = 1 × 1024 + 0 = 1024
	- Coincidência: virtual 1024 → físico 1024

3. Página 4 → Frame 4
	- Endereço virtual 4096 = página 4, offset 0
	- Frame alocado: 4 (quinto frame livre)
	- Endereço físico = 4 × 1024 + 0 = 4096
	- Coincidência: virtual 4096 → físico 4096
## Por que depois não coincide
Olhando a linha 22-23:
- Página 8 → Frame 6 → Físico = 6144 (não coincide; página 8, frame 6)
- Página 16 → Frame 7 → Físico = 7168 (não coincide; página 16, frame 7)
## Por que isso acontece
1. Alocação sequencial no início: find_free_frame() aloca sequencialmente (0, 1, 2, 3...), então inicialmente página N tende a ir para frame N.

2. Depois de mais alocações, não há mais relação direta: frames já ocupados ou política de alocação fazem a correspondência mudar.

