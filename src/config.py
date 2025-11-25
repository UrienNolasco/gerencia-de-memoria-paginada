class Config:
    """
    Classe que armazena todos os parâmetros configuráveis do simulador
    e pré-calcula valores auxiliares para otimização.
    """
    
    def __init__(self):
        self.virtual_address_bits = 0  
        self.physical_memory_bits = 0  
        self.page_size_bits = 0  
        self.tlb_size_bits = 0 
        
        self.text_segment_bits = 0  
        self.data_segment_bits = 0 
        self.stack_segment_bits = 0  
        
        self.page_table_levels = 1  
        
        self.offset_bits = 0  
        self.page_number_bits = 0  
        self.offset_mask = 0  
        self.page_number_mask = 0  
        
        
        self.bits_per_level = 0  # numero de bits por nivel da tabela de paginas
        self.entries_per_table = 0  # numero de entradas por tabela (2^bits_per_level)
        self.level_masks = []  # mascaras para extrair indice de cada nivel
        self.level_shifts = []  # shifts para extrair indice de cada nivel
        
        self.virtual_address_size = 0  
        self.physical_memory_size = 0  
        self.page_size = 0  
        self.tlb_size = 0  
        self.num_frames = 0  
        
    def set_parameters(self, 
                      virtual_address_bits: int,
                      physical_memory_bits: int,
                      page_size_bits: int,
                      tlb_size_bits: int,
                      text_segment_bits: int,
                      data_segment_bits: int,
                      stack_segment_bits: int,
                      page_table_levels: int = 1):
        """
        Define os parâmetros do sistema e pré-calcula todos os valores auxiliares.
        
        Args:
            virtual_address_bits: Tamanho do espaço de endereços virtuais (em bits)
            physical_memory_bits: Tamanho da memória física (em bits)
            page_size_bits: Tamanho da página (em bits)
            tlb_size_bits: Número de entradas da TLB (em bits)
            text_segment_bits: Tamanho do segmento .text (em bits)
            data_segment_bits: Tamanho do segmento .data (em bits)
            stack_segment_bits: Tamanho do segmento .stack (em bits)
            page_table_levels: Número de níveis da tabela de páginas (1, 2 ou 3)
        """
        self.virtual_address_bits = virtual_address_bits
        self.physical_memory_bits = physical_memory_bits
        self.page_size_bits = page_size_bits
        self.tlb_size_bits = tlb_size_bits
        self.text_segment_bits = text_segment_bits
        self.data_segment_bits = data_segment_bits
        self.stack_segment_bits = stack_segment_bits
        self.page_table_levels = page_table_levels
        
        # calcula valores em unidades (nao em bits)
        self.virtual_address_size = 2 ** virtual_address_bits
        self.physical_memory_size = 2 ** physical_memory_bits
        self.page_size = 2 ** page_size_bits
        self.tlb_size = 2 ** tlb_size_bits
        self.num_frames = self.physical_memory_size // self.page_size
        
            # Pré-calcula valores para operações de bits
        self._calculate_bit_operations()
        
    def _calculate_bit_operations(self):
        """
        Pré-calcula máscaras e valores para operações de bits otimizadas.
        Isso evita usar divisão/módulo durante a tradução de endereços.
        """
        # o offset usa o mesmo numero de bits que o tamanho da pagina
        self.offset_bits = self.page_size_bits
        
        # o numero da pagina usa o restante dos bits
        self.page_number_bits = self.virtual_address_bits - self.offset_bits
        
        # mascaras para extrair o offset: (2^offset_bits) - 1
        self.offset_mask = (1 << self.offset_bits) - 1
        
        # mascaras para extrair o numero da pagina: todos os bits exceto o offset
        self.page_number_mask = ((1 << self.page_number_bits) - 1) << self.offset_bits
        
        # pré-calcula valores para tabelas multinível
        self._calculate_multilevel_bits()
    
    def _calculate_multilevel_bits(self):
        """
        Pré-calcula valores auxiliares para tabelas de páginas multinível.
        
        Estratégia:
        - Cada tabela deve ter tamanho igual a uma página (page_size)
        - Assumindo que cada entrada da tabela ocupa 4 bytes (um ponteiro/frame)
        - Entradas por tabela = page_size / 4 = 2^(page_size_bits - 2)
        - Mas vamos usar page_size_bits diretamente para simplicidade
        - Cada nível usa page_size_bits bits (ex: se page_size = 1024 bytes = 2^10, cada nível usa 10 bits)
        
        Para 2 níveis: divide page_number_bits em 2 partes iguais (ou quase iguais)
        Para 3 níveis: divide page_number_bits em 3 partes iguais (ou quase iguais)
        """
        if self.page_table_levels == 1:
            self.bits_per_level = self.page_number_bits
            self.entries_per_table = 2 ** self.bits_per_level
            self.level_masks = []
            self.level_shifts = []
        elif self.page_table_levels == 2:
            # Exemplo: se page_number_bits = 20, então nível 1 usa 10 bits, nível 2 usa 10 bits
            bits_level1 = self.page_number_bits // 2
            bits_level2 = self.page_number_bits - bits_level1  # Restante
            
            self.bits_per_level = bits_level1 
            self.entries_per_table = 2 ** bits_level1  
            
            shift_level1 = bits_level2  
            mask_level1 = ((1 << bits_level1) - 1) << shift_level1
            
            shift_level2 = 0  
            mask_level2 = (1 << bits_level2) - 1
            
            self.level_masks = [mask_level1, mask_level2]
            self.level_shifts = [shift_level1, shift_level2]
        elif self.page_table_levels == 3:
            bits_per_level = self.page_number_bits // 3
            remainder = self.page_number_bits % 3
            
            bits_level1 = bits_per_level + (1 if remainder >= 1 else 0)
            bits_level2 = bits_per_level + (1 if remainder >= 2 else 0)
            bits_level3 = bits_per_level
            
            self.bits_per_level = bits_level1  
            self.entries_per_table = 2 ** bits_level1  
            
            shift_level1 = bits_level2 + bits_level3
            mask_level1 = ((1 << bits_level1) - 1) << shift_level1
            
            shift_level2 = bits_level3
            mask_level2 = ((1 << bits_level2) - 1) << shift_level2

            shift_level3 = 0
            mask_level3 = (1 << bits_level3) - 1
            
            self.level_masks = [mask_level1, mask_level2, mask_level3]
            self.level_shifts = [shift_level1, shift_level2, shift_level3]
    
    def calculate_indices(self, page_number: int) -> list:
        """
        Calcula os índices para cada nível da tabela de páginas multinível.
        
        Para tabela de 2 níveis:
        - Divide page_number em [índice_nível1] [índice_nível2]
        - Usa operações de bits para extrair cada índice
        
        Para tabela de 3 níveis:
        - Divide page_number em [índice_nível1] [índice_nível2] [índice_nível3]
        
        Args:
            page_number: Número da página virtual.
            
        Returns:
            Lista com os índices para cada nível (em ordem: nível 1, nível 2, ...).
        """
        if self.page_table_levels == 1:
            # retorna apenas o page_number
            return [page_number]
        elif self.page_table_levels == 2:
            # divide em 2 índices usando shifts e máscaras
            bits_level1 = self.page_number_bits // 2
            bits_level2 = self.page_number_bits - bits_level1
            
            index1 = (page_number >> bits_level2) & ((1 << bits_level1) - 1)
            index2 = page_number & ((1 << bits_level2) - 1)
            return [index1, index2]
        elif self.page_table_levels == 3:
            # divide em 3 índices
            bits_per_level = self.page_number_bits // 3
            remainder = self.page_number_bits % 3
            bits_level1 = bits_per_level + (1 if remainder >= 1 else 0)
            bits_level2 = bits_per_level + (1 if remainder >= 2 else 0)
            bits_level3 = bits_per_level
            
            # bits mais significativos
            index1 = (page_number >> (bits_level2 + bits_level3)) & ((1 << bits_level1) - 1)
            # bits intermediários
            index2 = (page_number >> bits_level3) & ((1 << bits_level2) - 1)
            # bits menos significativos
            index3 = page_number & ((1 << bits_level3) - 1)
            return [index1, index2, index3]
        else:
            return []
        
    def get_offset(self, virtual_address: int) -> int:
        """
        Extrai o offset de um endereço virtual usando operação de bits.
        
        Args:
            virtual_address: Endereço virtual
            
        Returns:
            Offset do endereço virtual
        """
        return virtual_address & self.offset_mask
    
    def get_page_number(self, virtual_address: int) -> int:
        """
        Extrai o número da página de um endereço virtual usando operação de bits.
        
        Args:
            virtual_address: Endereço virtual
            
        Returns:
            Número da página virtual
        """
        return virtual_address >> self.offset_bits
    
    def calculate_bss_segment_bits(self) -> int:
        """
        Calcula o tamanho do segmento .bss baseado nos outros segmentos.
        O .bss é o restante do espaço de endereços virtuais.
        
        Returns:
            Tamanho do segmento .bss em bits
        """
        # .bss é calculado como o restante do espaço virtual  depois do .text, .data e .stack
        used_bits = max(
            self.text_segment_bits,
            self.data_segment_bits,
            self.stack_segment_bits
        )
        return self.virtual_address_bits - used_bits
    
    def validate(self) -> bool:
        """
        Valida se os parâmetros estão corretos.
        
        Returns:
            True se válido, False caso contrário
        """
        if self.virtual_address_size < self.physical_memory_size:
            return False
        
        if self.physical_memory_size % self.page_size != 0:
            return False
        
        if self.page_table_levels not in [1, 2, 3]:
            return False
        
        return True

