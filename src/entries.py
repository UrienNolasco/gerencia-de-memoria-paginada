"""
Módulo entries.py - Define as estruturas de dados para entradas da tabela de páginas e TLB.
"""


class PageTableEntry:
    """
    Representa uma entrada da tabela de páginas.
    
    Uma entrada da tabela de páginas mapeia uma página virtual para um frame físico.
    """
    
    def __init__(self, frame_number: int = -1, valid: bool = False):
        """
        Inicializa uma entrada da tabela de páginas.
        
        Args:
            frame_number: Número do frame (moldura) físico. -1 indica que a entrada está livre/inválida.
            valid: Bit de validade. True se a entrada contém um mapeamento válido.
        """
        self.frame_number = frame_number  # Número do frame físico (-1 se livre)
        self.valid = valid  # Bit de validade (True se válido, False se inválido)
    
    def is_valid(self) -> bool:
        """
        Verifica se a entrada é válida.
        
        Returns:
            True se a entrada é válida, False caso contrário.
        """
        return self.valid and self.frame_number != -1
    
    def invalidate(self):
        """
        Invalida a entrada da tabela de páginas.
        """
        self.valid = False
        self.frame_number = -1
    
    def set_frame(self, frame_number: int):
        """
        Define o frame físico associado a esta entrada e marca como válida.
        
        Args:
            frame_number: Número do frame físico.
        """
        self.frame_number = frame_number
        self.valid = True
    
    def __repr__(self) -> str:
        """
        Representação em string da entrada para debug.
        """
        if self.is_valid():
            return f"PageTableEntry(frame={self.frame_number}, valid=True)"
        else:
            return f"PageTableEntry(frame=-1, valid=False)"


class TLBEntry:
    """
    Representa uma entrada da TLB (Translation Lookaside Buffer).
    
    Uma entrada da TLB cacheia um mapeamento de página virtual para frame físico,
    evitando acesso à tabela de páginas.
    
    NOTA: A política FIFO é gerenciada pela classe TLB usando uma lista/deque,
    não há necessidade de timestamps aqui.
    """
    
    def __init__(self, virtual_page_number: int, frame_number: int):
        """
        Inicializa uma entrada da TLB.
        
        Args:
            virtual_page_number: Número da página virtual.
            frame_number: Número do frame físico correspondente.
        """
        self.virtual_page_number = virtual_page_number  # Número da página virtual
        self.frame_number = frame_number  # Número do frame físico correspondente
    
    def matches(self, virtual_page_number: int) -> bool:
        """
        Verifica se esta entrada corresponde a uma página virtual específica.
        
        Args:
            virtual_page_number: Número da página virtual a ser verificada.
            
        Returns:
            True se a entrada corresponde à página virtual, False caso contrário.
        """
        return self.virtual_page_number == virtual_page_number
    
    def __repr__(self) -> str:
        """
        Representação em string da entrada para debug.
        """
        return f"TLBEntry(vpage={self.virtual_page_number}, frame={self.frame_number})"

