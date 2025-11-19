"""
Módulo physical_memory.py - Gerencia a memória física e implementa política LRU.
"""

from typing import Optional


class PhysicalMemory:
    """
    Gerencia a memória física do sistema.
    
    Esta classe mantém um vetor de frames e implementa a política LRU (Least Recently Used)
    para substituição de páginas quando a memória está cheia.
    
    Otimização: O LRU é gerenciado aqui usando frame_access_times, que é muito mais
    eficiente (O(n)) do que varrer toda a tabela de páginas.
    """
    
    def __init__(self, num_frames: int):
        """
        Inicializa a memória física.
        
        Args:
            num_frames: Número de frames (molduras) na memória física.
        """
        self.frames = [-1] * num_frames  # Inicializa todos os frames como livres (-1)
        
        self.frame_access_times = [0] * num_frames # Timestamp de acesso de cada frame
        
        self.global_time = 0
        
        self.num_frames = num_frames
    
    def touch_frame(self, frame_number: int):
        """
        Atualiza o timestamp de acesso de um frame.
        
        Este método deve ser chamado pela MMU após cada tradução bem-sucedida
        (seja via TLB ou Page Table) para atualizar o rastreamento de LRU.
        
        Args:
            frame_number: Número do frame que foi acessado.
        """
        if 0 <= frame_number < self.num_frames:
            self.global_time += 1
            self.frame_access_times[frame_number] = self.global_time
    
    def is_frame_free(self, frame_number: int) -> bool:
        """
        Verifica se um frame específico está livre.
        
        Args:
            frame_number: Número do frame a ser verificado.
            
        Returns:
            True se o frame está livre (valor -1), False caso contrário.
        """
        if 0 <= frame_number < self.num_frames:
            return self.frames[frame_number] == -1
        return False
    
    def has_free_frame(self) -> bool:
        """
        Verifica se há algum frame livre na memória física.
        
        Returns:
            True se há pelo menos um frame livre, False caso contrário.
        """
        return -1 in self.frames
    
    def find_free_frame(self) -> Optional[int]:
        """
        Encontra o primeiro frame livre disponível.
        
        Returns:
            Número do primeiro frame livre encontrado, ou None se não houver frames livres.
        """
        for i in range(self.num_frames):
            if self.frames[i] == -1:
                return i
        return None
    
    def find_lru_frame(self) -> int:
        """
        Encontra o frame menos recentemente usado (LRU) para substituição.
        
        Este método procura o frame com o menor timestamp em frame_access_times.
        Complexidade: O(n), onde n é o número de frames.
        Muito mais eficiente que varrer toda a tabela de páginas!
        
        Returns:
            Número do frame LRU (menos recentemente usado).
        """
        # Encontra o frame com menor timestamp (apenas frames ocupados)
        min_time = float('inf')
        lru_frame = 0
        
        for i in range(self.num_frames):
            # Ignora frames livres (-1), pois eles não devem ser substituídos
            # Considera apenas frames ocupados
            if self.frames[i] != -1 and self.frame_access_times[i] < min_time:
                min_time = self.frame_access_times[i]
                lru_frame = i
        
        return lru_frame
    
    def allocate_frame(self) -> tuple:
        """
        Aloca um frame na memória física.
        
        Este método:
        1. Verifica se há frame livre (valor -1)
        2. Se memória cheia, encontra frame vítima usando LRU
        3. Atualiza frame_access_times com timestamp atual
        4. Retorna número do frame alocado e se foi reutilizado
        
        Returns:
            Tupla (frame_number, was_reused):
            - frame_number: Número do frame alocado (pode ser um frame livre ou um frame LRU)
            - was_reused: True se o frame foi reutilizado via LRU, False se era livre
        """
        free_frame = self.find_free_frame()
        was_reused = False
        
        if free_frame is not None:
            frame_number = free_frame
        else:
            frame_number = self.find_lru_frame()
            was_reused = True
        
        self.touch_frame(frame_number)
        
        self.frames[frame_number] = 0
        
        return (frame_number, was_reused)
    
    def free_frame(self, frame_number: int):
        """
        Libera um frame na memória física.
        
        Args:
            frame_number: Número do frame a ser liberado.
        """
        if 0 <= frame_number < self.num_frames:
            self.frames[frame_number] = -1
            self.frame_access_times[frame_number] = 0
    
    def get_frame_status(self, frame_number: int) -> int:
        """
        Retorna o status de um frame.
        
        Args:
            frame_number: Número do frame.
            
        Returns:
            -1 se o frame está livre, ou o valor armazenado se está ocupado.
        """
        if 0 <= frame_number < self.num_frames:
            return self.frames[frame_number]
        return -1
    
    def get_all_frames(self) -> list:
        """
        Retorna uma cópia do vetor de frames.
        
        Returns:
            Lista com o status de todos os frames.
        """
        return self.frames.copy()
    
    def __repr__(self) -> str:
        """
        Representação em string da memória física para debug.
        """
        free_count = sum(1 for frame in self.frames if frame == -1)
        return f"PhysicalMemory(frames={self.num_frames}, free={free_count}, global_time={self.global_time})"

