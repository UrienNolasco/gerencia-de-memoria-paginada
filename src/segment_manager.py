"""
Módulo segment_manager.py - Gerencia segmentos de memória virtual.
"""

from typing import Optional
from config import Config


class SegmentManager:
    """
    Gerencia os segmentos de memória virtual (.text, .data, .bss, .stack).
    
    Esta classe calcula os limites de cada segmento e identifica qual segmento
    um endereço virtual pertence.
    
    Organização típica dos segmentos:
    - .text: código do programa (início do espaço virtual)
    - .data: dados inicializados (após .text)
    - .bss: dados não inicializados (após .data)
    - .stack: pilha (pode estar no final ou separado)
    """
    
    SEGMENT_TEXT = ".text"
    SEGMENT_DATA = ".data"
    SEGMENT_BSS = ".bss"
    SEGMENT_STACK = ".stack"
    SEGMENT_INVALID = "INVALID"
    
    def __init__(self, config: Config):
        """
        Inicializa o gerenciador de segmentos.
        
        Args:
            config: Objeto Config com os parâmetros do sistema.
        """
        self.config = config

        self.text_size = 2 ** config.text_segment_bits
        self.data_size = 2 ** config.data_segment_bits
        self.stack_size = 2 ** config.stack_segment_bits
        
        self.text_start = 0
        self.text_end = self.text_size - 1
        
        self.data_start = self.text_end + 1
        self.data_end = self.data_start + self.data_size - 1
        
        self.stack_start = config.virtual_address_size - self.stack_size
        self.stack_end = config.virtual_address_size - 1
        
        self.bss_start = self.data_end + 1
        self.bss_end = self.stack_start - 1
        
        # Calcula o tamanho do segmento .bss
        if self.bss_start <= self.bss_end:
            self.bss_size = self.bss_end - self.bss_start + 1
        else:
            # Se não houver espaço para .bss (sobreposição), reduz .bss para 0
            self.bss_size = 0
            self.bss_start = self.data_end + 1
            self.bss_end = self.data_end
    
    def get_segment(self, virtual_address: int) -> str:
        """
        Identifica qual segmento um endereço virtual pertence.
        
        Args:
            virtual_address: Endereço virtual a ser verificado.
            
        Returns:
            Nome do segmento (.text, .data, .bss, .stack) ou SEGMENT_INVALID se inválido.
        """
        if not self.is_valid_address(virtual_address):
            return self.SEGMENT_INVALID
        
        # Verifica cada segmento (ordem: .text, .data, .stack, .bss)
        if self.text_start <= virtual_address <= self.text_end:
            return self.SEGMENT_TEXT
        elif self.data_start <= virtual_address <= self.data_end:
            return self.SEGMENT_DATA
        elif self.stack_start <= virtual_address <= self.stack_end:
            return self.SEGMENT_STACK
        elif self.bss_start <= virtual_address <= self.bss_end:
            return self.SEGMENT_BSS
        else:
            # Endereço está no espaço virtual, mas não em nenhum segmento definido
            return self.SEGMENT_INVALID
    
    def is_valid_address(self, virtual_address: int) -> bool:
        """
        Valida se um endereço virtual está no espaço de endereços válido.
        
        Args:
            virtual_address: Endereço virtual a ser validado.
            
        Returns:
            True se o endereço é válido, False caso contrário.
        """
        return 0 <= virtual_address < self.config.virtual_address_size
    
    def is_in_segment(self, virtual_address: int, segment_name: str) -> bool:
        """
        Verifica se um endereço virtual está em um segmento específico.
        
        Args:
            virtual_address: Endereço virtual a ser verificado.
            segment_name: Nome do segmento (.text, .data, .bss, .stack).
            
        Returns:
            True se o endereço está no segmento, False caso contrário.
        """
        return self.get_segment(virtual_address) == segment_name
    
    def get_segment_info(self, segment_name: str) -> Optional[dict]:
        """
        Retorna informações sobre um segmento específico.
        
        Args:
            segment_name: Nome do segmento.
            
        Returns:
            Dicionário com informações do segmento (start, end, size) ou None se inválido.
        """
        if segment_name == self.SEGMENT_TEXT:
            return {
                'name': self.SEGMENT_TEXT,
                'start': self.text_start,
                'end': self.text_end,
                'size': self.text_size
            }
        elif segment_name == self.SEGMENT_DATA:
            return {
                'name': self.SEGMENT_DATA,
                'start': self.data_start,
                'end': self.data_end,
                'size': self.data_size
            }
        elif segment_name == self.SEGMENT_BSS:
            return {
                'name': self.SEGMENT_BSS,
                'start': self.bss_start,
                'end': self.bss_end,
                'size': self.bss_size
            }
        elif segment_name == self.SEGMENT_STACK:
            return {
                'name': self.SEGMENT_STACK,
                'start': self.stack_start,
                'end': self.stack_end,
                'size': self.stack_size
            }
        else:
            return None
    
    def get_all_segments_info(self) -> list:
        """
        Retorna informações sobre todos os segmentos.
        
        Returns:
            Lista de dicionários com informações de cada segmento.
        """
        segments = []
        for seg_name in [self.SEGMENT_TEXT, self.SEGMENT_DATA, 
                         self.SEGMENT_BSS, self.SEGMENT_STACK]:
            info = self.get_segment_info(seg_name)
            if info:
                segments.append(info)
        return segments
    
    def __repr__(self) -> str:
        """
        Representação em string do gerenciador de segmentos para debug.
        """
        return (f"SegmentManager(text=[{self.text_start}:{self.text_end}], "
                f"data=[{self.data_start}:{self.data_end}], "
                f"bss=[{self.bss_start}:{self.bss_end}], "
                f"stack=[{self.stack_start}:{self.stack_end}])")

