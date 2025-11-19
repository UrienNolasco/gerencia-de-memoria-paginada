Explicação do Problema 1: Falta de Invalidação na Substituição LRU
# O que está acontecendo atualmente
Cenário:
Página Virtual 5 mapeada para Frame 2
Tabela de Páginas: PageTable[5] → frame=2, valid=True
Memória Física: frames[2] = 0 (ocupado)
TLB pode conter: Página 5 → Frame 2
Memória física fica cheia (16 frames ocupados)
Novo acesso requer a Página Virtual 10 (não está em memória)
allocate_frame() é chamado na linha 140 de mmu.py
find_lru_frame() encontra o Frame 2 como vítima (menos usado)
O Frame 2 é reutilizado: frames[2] = 0 (linha 129)
A Página 10 é mapeada para o Frame 2
page_table.insert_mapping(10, 2) (linha 143)
Agora: PageTable[10] → frame=2, valid=True
Problema:
A PageTable[5] ainda aponta para o Frame 2 com valid=True
Resultado: duas páginas virtuais diferentes apontam para o mesmo frame físico
Por que isso é um problema
Inconsistência no mapeamento:
PageTable[5] → frame=2, valid=True
PageTable[10] → frame=2, valid=True
Apenas a Página 10 deveria estar mapeada para o Frame 2

# Como deveria funcionar
Antes de reutilizar um frame via LRU:
Identificar qual página virtual estava mapeada para esse frame
Buscar na tabela de páginas qual entrada aponta para o frame vítima
Percorrer entradas válidas até encontrar frame_number == frame_vítima
Invalidar a entrada na tabela de páginas
Chamar page_table.invalidate_page(página_virtual_antiga)
Remover da TLB (se existir)
Remover entrada da TLB que mapeia página_virtual_antiga → frame_vítima
Só então mapear a nova página
Prosseguir com page_table.insert_mapping(nova_página, frame_vítima)


Correção implementada
1. src/physical_memory.py
allocate_frame() agora retorna uma tupla (frame_number, was_reused):
frame_number: número do frame alocado
was_reused: True se o frame foi reutilizado via LRU, False se era livre
2. src/page_table.py
Adicionado find_page_by_frame(frame_number):
Encontra qual página virtual está mapeada para um frame físico específico
Funciona com tabelas de 1, 2 ou 3 níveis
Usado antes de invalidar a página antiga na substituição LRU
3. src/tlb.py
Adicionado remove_entry(virtual_page_number):
Remove uma entrada específica da TLB por número de página virtual
Retorna True se encontrou e removeu, False caso contrário
4. src/mmu.py
Atualizado o fluxo de page fault (linhas 133-161):
Ao alocar um frame, verifica se foi reutilizado via LRU
Se sim:
Encontra a página virtual antiga mapeada para esse frame
Invalida a entrada na tabela de páginas
Remove a entrada da TLB (se existir)
Depois mapeia a nova página normalmente
Comportamento após a correção
Quando um frame é reutilizado via LRU:
A página virtual antiga é identificada automaticamente
Sua entrada na tabela de páginas é invalidada
Sua entrada na TLB é removida (se existir)
A nova página é mapeada corretamente
Agora não há mais inconsistências onde duas páginas virtuais apontam para o mesmo frame físico simultaneamente.