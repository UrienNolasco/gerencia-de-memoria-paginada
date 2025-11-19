"""
Módulo tlb.py - Implementa a TLB (Translation Lookaside Buffer) com política FIFO.
"""

from typing import Optional
from entries import TLBEntry
from config import Config


class TLB:
    """
    Implementa a TLB (Translation Lookaside Buffer) com política FIFO.
    
    A TLB é um cache de traduções de páginas virtuais para frames físicos.
    Quando uma tradução é encontrada na TLB (TLB hit), não é necessário
    acessar a tabela de páginas, melhorando a performance.
    
    Política FIFO: Quando a TLB está cheia, a entrada mais antiga é removida
    (First In, First Out). A ordem de inserção na lista já implementa FIFO
    naturalmente, sem necessidade de timestamps.
    """
    
    def __init__(self, config: Config):
        """
        Inicializa a TLB.
        
        Args:
            config: Objeto Config com os parâmetros do sistema.
        """
        self.config = config
        self.max_size = config.tlb_size  # Tamanho máximo da TLB
        
        # Lista de entradas da TLB (FIFO: primeiro elemento é o mais antigo)
        # Usamos lista simples do Python - FIFO é implementado naturalmente pela ordem
        self.entries = []  # Lista de TLBEntry
        
        # Contadores de estatísticas
        self.hits = 0  # Número de TLB hits
        self.misses = 0  # Número de TLB misses
    
    def lookup(self, virtual_page_number: int) -> Optional[int]:
        """
        Busca uma tradução na TLB.
        
        Args:
            virtual_page_number: Número da página virtual a ser traduzida.
            
        Returns:
            Número do frame físico se encontrado (TLB hit), None caso contrário (TLB miss).
        """
        # Procura a entrada na TLB
        for entry in self.entries:
            if entry.matches(virtual_page_number):
                # TLB hit: tradução encontrada
                self.hits += 1
                return entry.frame_number
        
        # TLB miss: tradução não encontrada
        self.misses += 1
        return None
    
    def remove_entry(self, virtual_page_number: int) -> bool:
        """
        Remove uma entrada da TLB baseado no número da página virtual.
        
        Args:
            virtual_page_number: Número da página virtual a ser removida.
            
        Returns:
            True se a entrada foi encontrada e removida, False caso contrário.
        """
        initial_size = len(self.entries)
        self.entries = [e for e in self.entries if e.virtual_page_number != virtual_page_number]
        return len(self.entries) < initial_size
    
    def insert(self, virtual_page_number: int, frame_number: int):
        """
        Insere uma tradução na TLB usando política FIFO.
        
        Se a TLB não estiver cheia, adiciona a nova entrada no final.
        Se a TLB estiver cheia, remove a entrada mais antiga (primeiro elemento)
        e adiciona a nova entrada no final.
        
        Args:
            virtual_page_number: Número da página virtual.
            frame_number: Número do frame físico correspondente.
        """
        # Verifica se já existe uma entrada para esta página virtual
        # Se existir, remove-a para atualizar (evita duplicatas)
        self.entries = [e for e in self.entries if e.virtual_page_number != virtual_page_number]
        
        # Cria nova entrada
        new_entry = TLBEntry(virtual_page_number, frame_number)
        
        # Verifica se a TLB está cheia
        if len(self.entries) >= self.max_size:
            # TLB cheia: remove entrada mais antiga (primeiro elemento) - FIFO
            self.entries.pop(0)
        
        # Adiciona nova entrada no final (mais recente)
        self.entries.append(new_entry)
    
    def is_full(self) -> bool:
        """
        Verifica se a TLB está cheia.
        
        Returns:
            True se a TLB está cheia, False caso contrário.
        """
        return len(self.entries) >= self.max_size
    
    def get_hit_rate(self) -> float:
        """
        Calcula a taxa de TLB hits.
        
        Returns:
            Taxa de hits (entre 0.0 e 1.0), ou 0.0 se não houver acessos.
        """
        total = self.hits + self.misses
        if total == 0:
            return 0.0
        return self.hits / total
    
    def get_miss_rate(self) -> float:
        """
        Calcula a taxa de TLB misses.
        
        Returns:
            Taxa de misses (entre 0.0 e 1.0), ou 0.0 se não houver acessos.
        """
        total = self.hits + self.misses
        if total == 0:
            return 0.0
        return self.misses / total
    
    def get_statistics(self) -> dict:
        """
        Retorna estatísticas da TLB.
        
        Returns:
            Dicionário com estatísticas (hits, misses, hit_rate, miss_rate, size).
        """
        return {
            'hits': self.hits,
            'misses': self.misses,
            'hit_rate': self.get_hit_rate(),
            'miss_rate': self.get_miss_rate(),
            'size': len(self.entries),
            'max_size': self.max_size
        }
    
    def clear(self):
        """
        Limpa todas as entradas da TLB.
        """
        self.entries.clear()
        self.hits = 0
        self.misses = 0
    
    def get_entries(self) -> list:
        """
        Retorna uma lista com todas as entradas da TLB.
        
        Returns:
            Lista de TLBEntry (cópia).
        """
        return self.entries.copy()
    
    def get_contents(self) -> list:
        """
        Retorna o conteúdo da TLB no formato esperado para saída.
        
        Returns:
            Lista de dicionários com informações sobre cada entrada.
        """
        contents = []
        for entry in self.entries:
            contents.append({
                'virtual_page': entry.virtual_page_number,
                'frame': entry.frame_number
            })
        return contents
    
    def __repr__(self) -> str:
        """
        Representação em string da TLB para debug.
        """
        hit_rate = self.get_hit_rate() * 100
        return f"TLB(size={len(self.entries)}/{self.max_size}, hits={self.hits}, misses={self.misses}, hit_rate={hit_rate:.2f}%)"

