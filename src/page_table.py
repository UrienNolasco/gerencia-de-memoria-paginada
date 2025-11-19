"""
Módulo page_table.py - Implementa a tabela de páginas multinível.
"""

from typing import Optional, Dict, List, Any
from entries import PageTableEntry
from config import Config


class PageTable:
    """
    Implementa a tabela de páginas para mapeamento virtual-físico.
    
    Suporta tabelas de 1, 2 ou 3 níveis.
    
    Para tabela de 1 nível:
    - O número da página virtual é usado diretamente como índice
    - table[page_number] = PageTableEntry(frame, valid)
    
    Para tabela de 2 níveis:
    - Divide o número da página em 2 índices: [índice_nível1] [índice_nível2]
    - table_level1[index1][index2] = PageTableEntry(frame, valid)
    
    Para tabela de 3 níveis:
    - Divide o número da página em 3 índices: [índice_nível1] [índice_nível2] [índice_nível3]
    - table_level1[index1][index2][index3] = PageTableEntry(frame, valid)
    """
    
    def __init__(self, config: Config):
        """
        Inicializa a tabela de páginas.
        
        Args:
            config: Objeto Config com os parâmetros do sistema.
        """
        self.config = config
        self.levels = config.page_table_levels
        
        # Calcula o número de páginas virtuais possíveis
        # Número de páginas = espaço virtual / tamanho da página
        self.num_virtual_pages = config.virtual_address_size // config.page_size
        
        # Calcula o número de entradas por tabela em cada nível
        if self.levels == 1:
            # Tabela de 1 nível: array simples indexado por número da página
            self.table = [PageTableEntry(-1, False) for _ in range(self.num_virtual_pages)]
        elif self.levels == 2:
            # Tabela de 2 níveis: tabela de nível 1 aponta para tabelas de nível 2
            # Calcula tamanho de cada nível
            bits_level1 = config.page_number_bits // 2
            bits_level2 = config.page_number_bits - bits_level1
            self.size_level1 = 2 ** bits_level1
            self.size_level2 = 2 ** bits_level2
            
            # Tabela de nível 1: cada entrada pode apontar para uma tabela de nível 2
            # Usamos None para indicar que a tabela de nível 2 ainda não foi criada
            self.table_level1 = [None] * self.size_level1
        elif self.levels == 3:
            # Tabela de 3 níveis: nível 1 → nível 2 → nível 3
            bits_per_level = config.page_number_bits // 3
            remainder = config.page_number_bits % 3
            bits_level1 = bits_per_level + (1 if remainder >= 1 else 0)
            bits_level2 = bits_per_level + (1 if remainder >= 2 else 0)
            bits_level3 = bits_per_level
            
            self.size_level1 = 2 ** bits_level1
            self.size_level2 = 2 ** bits_level2
            self.size_level3 = 2 ** bits_level3
            
            # Tabela de nível 1: cada entrada aponta para uma tabela de nível 2
            self.table_level1 = [None] * self.size_level1
        else:
            raise ValueError(f"Número de níveis inválido: {self.levels}")
    
    def _get_or_create_level2_table(self, index1: int) -> List[PageTableEntry]:
        """
        Obtém ou cria uma tabela de nível 2 para o índice do nível 1 especificado.
        
        Args:
            index1: Índice na tabela de nível 1.
            
        Returns:
            Lista (tabela de nível 2) para o índice especificado.
        """
        if self.table_level1[index1] is None:
            # Cria uma nova tabela de nível 2, inicializada com entradas inválidas
            self.table_level1[index1] = [PageTableEntry(-1, False) for _ in range(self.size_level2)]
        return self.table_level1[index1]
    
    def _get_or_create_level3_table(self, index1: int, index2: int) -> List[PageTableEntry]:
        """
        Obtém ou cria uma tabela de nível 3 para os índices especificados.
        
        Para tabela de 3 níveis:
        - table_level1[index1] = lista de tabelas de nível 2
        - Cada tabela de nível 2: lista de tabelas de nível 3
        - Cada tabela de nível 3: lista de PageTableEntry
        
        Args:
            index1: Índice na tabela de nível 1.
            index2: Índice na tabela de nível 2.
            
        Returns:
            Lista (tabela de nível 3) para os índices especificados.
        """
        # Obtém ou cria a tabela de nível 2
        level2_table = self._get_or_create_level2_table(index1)
        
        # Para tabela de 3 níveis, level2_table[index2] deve ser uma lista (tabela de nível 3)
        # Não uma PageTableEntry, mas uma lista de PageTableEntry
        if level2_table[index2] is None or not isinstance(level2_table[index2], list):
            # Cria uma nova tabela de nível 3
            level3_table = [PageTableEntry(-1, False) for _ in range(self.size_level3)]
            level2_table[index2] = level3_table
        
        return level2_table[index2]
    
    def insert_mapping(self, virtual_page_number: int, frame_number: int) -> bool:
        """
        Insere um mapeamento de página virtual para frame físico.
        
        Args:
            virtual_page_number: Número da página virtual.
            frame_number: Número do frame físico.
            
        Returns:
            True se o mapeamento foi inserido com sucesso, False caso contrário.
        """
        # Valida o número da página
        if virtual_page_number < 0 or virtual_page_number >= self.num_virtual_pages:
            return False
        
        # Calcula os índices para cada nível
        indices = self.config.calculate_indices(virtual_page_number)
        
        if self.levels == 1:
            # Tabela de 1 nível: acesso direto
            entry = self.table[indices[0]]
            entry.set_frame(frame_number)
            return True
        elif self.levels == 2:
            # Tabela de 2 níveis: table_level1[index1][index2]
            index1, index2 = indices
            level2_table = self._get_or_create_level2_table(index1)
            entry = level2_table[index2]
            entry.set_frame(frame_number)
            return True
        elif self.levels == 3:
            # Tabela de 3 níveis: table_level1[index1][index2][index3]
            index1, index2, index3 = indices
            level2_table = self._get_or_create_level2_table(index1)
            level3_table = self._get_or_create_level3_table(index1, index2)
            entry = level3_table[index3]
            entry.set_frame(frame_number)
            return True
        else:
            return False
    
    def lookup(self, virtual_page_number: int) -> Optional[int]:
        """
        Consulta a tabela de páginas para encontrar o frame físico correspondente.
        
        Args:
            virtual_page_number: Número da página virtual.
            
        Returns:
            Número do frame físico se encontrado, None caso contrário (page fault).
        """
        # Valida o número da página
        if virtual_page_number < 0 or virtual_page_number >= self.num_virtual_pages:
            return None
        
        # Calcula os índices para cada nível
        indices = self.config.calculate_indices(virtual_page_number)
        
        if self.levels == 1:
            # Tabela de 1 nível: acesso direto
            entry = self.table[indices[0]]
            if entry.is_valid():
                return entry.frame_number
            else:
                return None
        elif self.levels == 2:
            # Tabela de 2 níveis: table_level1[index1][index2]
            index1, index2 = indices
            
            # Verifica se a tabela de nível 2 existe
            if self.table_level1[index1] is None:
                return None  # Page fault: tabela de nível 2 não criada
            
            entry = self.table_level1[index1][index2]
            if entry.is_valid():
                return entry.frame_number
            else:
                return None
        elif self.levels == 3:
            # Tabela de 3 níveis: table_level1[index1][index2][index3]
            index1, index2, index3 = indices
            
            # Verifica se a tabela de nível 2 existe
            if self.table_level1[index1] is None:
                return None  # Page fault: tabela de nível 2 não criada
            
            level2_table = self.table_level1[index1]
            # Verifica se a tabela de nível 3 existe
            if level2_table[index2] is None or not isinstance(level2_table[index2], list):
                return None  # Page fault: tabela de nível 3 não criada
            
            level3_table = level2_table[index2]
            entry = level3_table[index3]
            if entry.is_valid():
                return entry.frame_number
            else:
                return None
        else:
            return None
    
    def invalidate_page(self, virtual_page_number: int):
        """
        Invalida uma entrada da tabela de páginas.
        
        Args:
            virtual_page_number: Número da página virtual a ser invalidada.
        """
        if virtual_page_number >= 0 and virtual_page_number < self.num_virtual_pages:
            indices = self.config.calculate_indices(virtual_page_number)
            
            if self.levels == 1:
                self.table[indices[0]].invalidate()
            elif self.levels == 2:
                index1, index2 = indices
                if self.table_level1[index1] is not None:
                    self.table_level1[index1][index2].invalidate()
            elif self.levels == 3:
                index1, index2, index3 = indices
                if self.table_level1[index1] is not None:
                    level2_table = self.table_level1[index1]
                    if level2_table[index2] is not None and isinstance(level2_table[index2], list):
                        level2_table[index2][index3].invalidate()
    
    def find_page_by_frame(self, frame_number: int) -> Optional[int]:
        """
        Encontra qual página virtual está mapeada para um frame físico específico.
        
        Este método é usado quando um frame é reutilizado via LRU para invalidar
        a entrada da página virtual antiga antes de mapear uma nova página.
        
        Args:
            frame_number: Número do frame físico a ser pesquisado.
            
        Returns:
            Número da página virtual mapeada para o frame, ou None se não encontrado.
        """
        if self.levels == 1:
            # Tabela de 1 nível: percorre todas as páginas
            for page_num in range(self.num_virtual_pages):
                entry = self.table[page_num]
                if entry.is_valid() and entry.frame_number == frame_number:
                    return page_num
        elif self.levels == 2:
            # Tabela de 2 níveis: percorre todas as combinações de índices
            for index1 in range(self.size_level1):
                if self.table_level1[index1] is not None:
                    for index2 in range(self.size_level2):
                        entry = self.table_level1[index1][index2]
                        if entry.is_valid() and entry.frame_number == frame_number:
                            # Reconstrói o número da página
                            bits_level2 = self.config.page_number_bits - (self.config.page_number_bits // 2)
                            page_num = (index1 << bits_level2) | index2
                            return page_num
        elif self.levels == 3:
            # Tabela de 3 níveis: percorre todas as combinações de índices
            for index1 in range(self.size_level1):
                if self.table_level1[index1] is not None:
                    level2_table = self.table_level1[index1]
                    for index2 in range(self.size_level2):
                        if level2_table[index2] is not None and isinstance(level2_table[index2], list):
                            level3_table = level2_table[index2]
                            for index3 in range(self.size_level3):
                                entry = level3_table[index3]
                                if entry.is_valid() and entry.frame_number == frame_number:
                                    # Reconstrói o número da página
                                    bits_per_level = self.config.page_number_bits // 3
                                    remainder = self.config.page_number_bits % 3
                                    bits_level2 = bits_per_level + (1 if remainder >= 2 else 0)
                                    bits_level3 = bits_per_level
                                    page_num = (index1 << (bits_level2 + bits_level3)) | (index2 << bits_level3) | index3
                                    return page_num
        return None
    
    def get_entry(self, virtual_page_number: int) -> Optional[PageTableEntry]:
        """
        Retorna a entrada da tabela de páginas para uma página virtual específica.
        
        Args:
            virtual_page_number: Número da página virtual.
            
        Returns:
            PageTableEntry correspondente, ou None se inválido.
        """
        if virtual_page_number >= 0 and virtual_page_number < self.num_virtual_pages:
            indices = self.config.calculate_indices(virtual_page_number)
            
            if self.levels == 1:
                return self.table[indices[0]]
            elif self.levels == 2:
                index1, index2 = indices
                if self.table_level1[index1] is not None:
                    return self.table_level1[index1][index2]
                return None
            elif self.levels == 3:
                index1, index2, index3 = indices
                if self.table_level1[index1] is not None:
                    level2_table = self.table_level1[index1]
                    if level2_table[index2] is not None and isinstance(level2_table[index2], list):
                        return level2_table[index2][index3]
                return None
        return None
    
    def get_all_entries(self) -> list:
        """
        Retorna uma representação de todas as entradas da tabela de páginas.
        
        Returns:
            Lista com informações sobre todas as entradas.
        """
        entries = []
        
        if self.levels == 1:
            for page_num in range(self.num_virtual_pages):
                entry = self.table[page_num]
                if entry.is_valid():
                    entries.append({
                        'page': page_num,
                        'frame': entry.frame_number,
                        'valid': True
                    })
                else:
                    entries.append({
                        'page': page_num,
                        'frame': -1,
                        'valid': False
                    })
        elif self.levels == 2:
            # Para tabela de 2 níveis, percorre todas as combinações de índices
            for index1 in range(self.size_level1):
                if self.table_level1[index1] is not None:
                    for index2 in range(self.size_level2):
                        entry = self.table_level1[index1][index2]
                        # Reconstrói o número da página: index1 << bits_level2 | index2
                        bits_level2 = self.config.page_number_bits - (self.config.page_number_bits // 2)
                        page_num = (index1 << bits_level2) | index2
                        if entry.is_valid():
                            entries.append({
                                'page': page_num,
                                'frame': entry.frame_number,
                                'valid': True
                            })
        elif self.levels == 3:
            # Para tabela de 3 níveis, percorre todas as combinações de índices
            for index1 in range(self.size_level1):
                if self.table_level1[index1] is not None:
                    level2_table = self.table_level1[index1]
                    for index2 in range(self.size_level2):
                        if level2_table[index2] is not None and isinstance(level2_table[index2], list):
                            level3_table = level2_table[index2]
                            for index3 in range(self.size_level3):
                                entry = level3_table[index3]
                                # Reconstrói o número da página
                                bits_per_level = self.config.page_number_bits // 3
                                remainder = self.config.page_number_bits % 3
                                bits_level2 = bits_per_level + (1 if remainder >= 2 else 0)
                                bits_level3 = bits_per_level
                                page_num = (index1 << (bits_level2 + bits_level3)) | (index2 << bits_level3) | index3
                                if entry.is_valid():
                                    entries.append({
                                        'page': page_num,
                                        'frame': entry.frame_number,
                                        'valid': True
                                    })
        
        return entries
    
    def get_table_contents(self) -> list:
        """
        Retorna o conteúdo da tabela de páginas no formato esperado para saída.
        
        Returns:
            Lista onde cada elemento é -1 (entrada livre) ou o número do frame (entrada ocupada).
        """
        contents = []
        
        if self.levels == 1:
            for page_num in range(self.num_virtual_pages):
                entry = self.table[page_num]
                if entry.is_valid():
                    contents.append(entry.frame_number)
                else:
                    contents.append(-1)
        elif self.levels == 2:
            # Para tabela de 2 níveis, cria lista para todas as páginas possíveis
            for page_num in range(self.num_virtual_pages):
                frame = self.lookup(page_num)
                contents.append(frame if frame is not None else -1)
        elif self.levels == 3:
            # Para tabela de 3 níveis, cria lista para todas as páginas possíveis
            for page_num in range(self.num_virtual_pages):
                frame = self.lookup(page_num)
                contents.append(frame if frame is not None else -1)
        
        return contents
    
    def __repr__(self) -> str:
        """
        Representação em string da tabela de páginas para debug.
        """
        if self.levels == 1:
            valid_count = sum(1 for entry in self.table if entry.is_valid())
            return f"PageTable(levels={self.levels}, pages={self.num_virtual_pages}, valid={valid_count})"
        elif self.levels == 2:
            # Conta entradas válidas em tabelas de 2 níveis
            valid_count = 0
            for level2_table in self.table_level1:
                if level2_table is not None:
                    valid_count += sum(1 for entry in level2_table if entry.is_valid())
            return f"PageTable(levels={self.levels}, pages={self.num_virtual_pages}, valid={valid_count})"
        elif self.levels == 3:
            # Conta entradas válidas em tabelas de 3 níveis
            valid_count = 0
            for level2_table in self.table_level1:
                if level2_table is not None:
                    for level3_table in level2_table:
                        if level3_table is not None and isinstance(level3_table, list):
                            valid_count += sum(1 for entry in level3_table if entry.is_valid())
            return f"PageTable(levels={self.levels}, pages={self.num_virtual_pages}, valid={valid_count})"
        else:
            return f"PageTable(levels={self.levels})"
