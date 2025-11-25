"""
Módulo mmu.py - Implementa a MMU (Memory Management Unit).
"""

from typing import Optional, Dict, Any
from config import Config
from tlb import TLB
from page_table import PageTable
from physical_memory import PhysicalMemory
from segment_manager import SegmentManager


class MemoryManagementUnit:
    """
    Memory Management Unit (MMU) - Coordena todos os componentes do sistema de memória.
    
    A MMU é responsável por:
    - Traduzir endereços virtuais em endereços físicos
    - Coordenar TLB, PageTable, PhysicalMemory e SegmentManager
    - Gerenciar o fluxo completo: TLB → Page Table → Alocação de Frame
    - Atualizar timestamps LRU após cada tradução bem-sucedida
    """
    
    def __init__(self, config: Config):
        """
        Inicializa a MMU com todos os componentes.
        
        Args:
            config: Objeto Config com os parâmetros do sistema.
        """
        self.config = config
        
        # Inicializa todos os componentes
        self.tlb = TLB(config)
        self.page_table = PageTable(config)
        self.physical_memory = PhysicalMemory(config.num_frames)
        self.segment_manager = SegmentManager(config)
        
        # Contadores de estatísticas
        self.page_faults = 0  # Número de page faults (Page Table miss)
        self.total_translations = 0  # Número total de traduções
    
    def translate_address(self, virtual_address: int) -> Dict[str, Any]:
        """
        Traduz um endereço virtual em endereço físico.
        
        Fluxo completo:
        1. Identifica o segmento
        2. Extrai página e offset
        3. Consulta TLB (TLB hit → retorna frame)
        4. Se TLB miss: consulta Page Table
        5. Se Page Table miss: aloca novo frame e atualiza Page Table
        6. Atualiza TLB com a tradução
        7. Chama touch_frame() para atualizar LRU
        8. Retorna endereço físico
        
        Args:
            virtual_address: Endereço virtual a ser traduzido.
            
        Returns:
            Dicionário com informações sobre a tradução:
            - physical_address: Endereço físico calculado
            - segment: Nome do segmento (.text, .data, .bss, .stack)
            - page_number: Número da página virtual
            - frame_number: Número do frame físico
            - offset: Offset dentro da página
            - tlb_hit: True se TLB hit, False se TLB miss
            - page_fault: True se houve page fault (Page Table miss), False caso contrário
        """
        self.total_translations += 1
        
        #Identifica o segmento
        segment = self.segment_manager.get_segment(virtual_address)
        
        # Valida se o espaço virtual é valido
        if not self.segment_manager.is_valid_address(virtual_address):
            return {
                'physical_address': None,
                'segment': segment,
                'page_number': None,
                'frame_number': None,
                'offset': None,
                'tlb_hit': False,
                'page_fault': True,
                'error': 'Endereço virtual inválido'
            }
        
        #Aqui a gente extrai página e offset usando operações em bits
        page_number = self.config.get_page_number(virtual_address)
        offset = self.config.get_offset(virtual_address)
        
        #TLB primeiro
        frame_number = self.tlb.lookup(page_number)
        tlb_hit = frame_number is not None
        page_fault = False
        
        if tlb_hit:
            # Fluxo: TLB hit → touch_frame → retornar físico
            self.physical_memory.touch_frame(frame_number)
            physical_address = (frame_number * self.config.page_size) + offset
            
            return {
                'physical_address': physical_address,
                'segment': segment,
                'page_number': page_number,
                'frame_number': frame_number,
                'offset': offset,
                'tlb_hit': True,
                'page_fault': False
            }
        
        #TLB miss: consulta Page Table
        frame_number = self.page_table.lookup(page_number)
        
        if frame_number is not None:
            # Fluxo: TLB miss → Page Table hit → touch_frame → atualizar TLB → retornar físico
            self.physical_memory.touch_frame(frame_number)
            self.tlb.insert(page_number, frame_number)
            physical_address = (frame_number * self.config.page_size) + offset
            
            return {
                'physical_address': physical_address,
                'segment': segment,
                'page_number': page_number,
                'frame_number': frame_number,
                'offset': offset,
                'tlb_hit': False,
                'page_fault': False
            }
        
        #Page Table miss: precisa alocar novo frame
        self.page_faults += 1
        page_fault = True
        
        # Aloca um novo frame na memória física e atualiza LRU
        frame_number, was_reused = self.physical_memory.allocate_frame()
        
        # Se o frame foi reutilizado via LRU, invalida a página virtual antiga
        if was_reused:
            # Aqui encontra qual página virtual estava mapeada para o frame
            old_page_number = self.page_table.find_page_by_frame(frame_number)
            
            if old_page_number is not None:
                self.page_table.invalidate_page(old_page_number)
                
                self.tlb.remove_entry(old_page_number)
        
        self.page_table.insert_mapping(page_number, frame_number)
        
        self.tlb.insert(page_number, frame_number)
        
        physical_address = (frame_number * self.config.page_size) + offset
        
        return {
            'physical_address': physical_address,
            'segment': segment,
            'page_number': page_number,
            'frame_number': frame_number,
            'offset': offset,
            'tlb_hit': False,
            'page_fault': True
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Retorna estatísticas da MMU e de todos os componentes.
        
        Returns:
            Dicionário com estatísticas completas.
        """
        tlb_stats = self.tlb.get_statistics()
        
        return {
            'total_translations': self.total_translations,
            'page_faults': self.page_faults,
            'page_fault_rate': self.page_faults / self.total_translations if self.total_translations > 0 else 0.0,
            'tlb': {
                'hits': tlb_stats['hits'],
                'misses': tlb_stats['misses'],
                'hit_rate': tlb_stats['hit_rate'],
                'miss_rate': tlb_stats['miss_rate'],
                'size': tlb_stats['size'],
                'max_size': tlb_stats['max_size']
            },
            'physical_memory': {
                'num_frames': self.physical_memory.num_frames,
                'free_frames': sum(1 for f in self.physical_memory.frames if f == -1),
                'used_frames': sum(1 for f in self.physical_memory.frames if f != -1)
            },
            'page_table': {
                'num_pages': self.page_table.num_virtual_pages,
                'valid_entries': len([e for e in self.page_table.get_all_entries() if e.get('valid', False)])
            }
        }
    
    def get_tlb_contents(self) -> list:
        """
        Retorna o conteúdo da TLB.
        
        Returns:
            Lista com informações sobre cada entrada da TLB.
        """
        return self.tlb.get_contents()
    
    def get_page_table_contents(self) -> list:
        """
        Retorna o conteúdo da tabela de páginas.
        
        Returns:
            Lista com o conteúdo da tabela de páginas (-1 ou número do frame).
        """
        return self.page_table.get_table_contents()
    
    def get_physical_memory_contents(self) -> list:
        """
        Retorna o conteúdo da memória física.
        
        Returns:
            Lista com o conteúdo da memória física (-1 ou valor armazenado).
        """
        return self.physical_memory.get_all_frames()
    
    def __repr__(self) -> str:
        """
        Representação em string da MMU para debug.
        """
        return (f"MMU(translations={self.total_translations}, "
                f"page_faults={self.page_faults}, "
                f"tlb_hit_rate={self.tlb.get_hit_rate()*100:.2f}%)")

