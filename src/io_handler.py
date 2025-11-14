"""
Módulo io_handler.py - Gerencia entrada e saída de dados do simulador.
"""

import random
from typing import List, Optional
from mmu import MemoryManagementUnit


class IOHandler:
    """
    Gerencia a entrada e saída de dados do simulador.
    
    Funcionalidades:
    - Ler endereços virtuais de um arquivo
    - Gerar endereços aleatórios (para testes)
    - Escrever resultados no arquivo de saída
    """
    
    def __init__(self, mmu: MemoryManagementUnit):
        """
        Inicializa o handler de I/O.
        
        Args:
            mmu: Instância da MMU para acessar informações sobre traduções.
        """
        self.mmu = mmu
    
    def read_addresses_from_file(self, file_path: str) -> List[int]:
        """
        Lê endereços virtuais de um arquivo.
        
        O arquivo deve conter um endereço virtual por linha (em decimal).
        Linhas vazias ou que começam com '#' são ignoradas.
        
        Args:
            file_path: Caminho para o arquivo de entrada.
            
        Returns:
            Lista de endereços virtuais lidos do arquivo.
        """
        addresses = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    # Remove espaços em branco e quebra de linha
                    line = line.strip()
                    
                    # Ignora linhas vazias e comentários
                    if not line or line.startswith('#'):
                        continue
                    
                    try:
                        # Tenta converter para inteiro
                        address = int(line)
                        addresses.append(address)
                    except ValueError:
                        # Ignora linhas inválidas (mas poderia logar um aviso)
                        print(f"Aviso: Linha {line_num} ignorada (não é um número): {line}")
                        continue
        
        except FileNotFoundError:
            print(f"Erro: Arquivo não encontrado: {file_path}")
            return []
        except Exception as e:
            print(f"Erro ao ler arquivo {file_path}: {e}")
            return []
        
        return addresses
    
    def generate_random_addresses(self, num_addresses: int, 
                                  min_address: int = 0,
                                  max_address: Optional[int] = None) -> List[int]:
        """
        Gera endereços virtuais aleatórios para testes.
        
        Args:
            num_addresses: Número de endereços a serem gerados.
            min_address: Endereço mínimo (padrão: 0).
            max_address: Endereço máximo. Se None, usa o tamanho do espaço virtual da MMU.
            
        Returns:
            Lista de endereços virtuais aleatórios.
        """
        if max_address is None:
            max_address = self.mmu.config.virtual_address_size - 1
        
        # Garante que min_address e max_address estão dentro do espaço virtual válido
        min_address = max(0, min_address)
        max_address = min(max_address, self.mmu.config.virtual_address_size - 1)
        
        addresses = []
        for _ in range(num_addresses):
            address = random.randint(min_address, max_address)
            addresses.append(address)
        
        return addresses
    
    def write_results_to_file(self, file_path: str, translations: List[dict]):
        """
        Escreve os resultados das traduções no arquivo de saída.
        
        Formato da saída (conforme especificação):
        - Sequência de endereços virtuais e o segmento acessado
        - Endereços físicos gerados em função do mapeamento virtual-físico
        - Indicador de TLB hit/miss
        - Conteúdo da tabela de páginas
        - Conteúdo da memória física
        
        Args:
            file_path: Caminho para o arquivo de saída.
            translations: Lista de dicionários com informações sobre cada tradução.
        """
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                # Cabeçalho
                f.write("=" * 80 + "\n")
                f.write("SIMULADOR DE SISTEMA DE GERÊNCIA DE MEMÓRIA PAGINADA\n")
                f.write("=" * 80 + "\n\n")
                
                # Seção 1: Traduções de endereços
                f.write("SEÇÃO 1: TRADUÇÕES DE ENDEREÇOS VIRTUAIS\n")
                f.write("-" * 80 + "\n")
                f.write(f"{'Endereço Virtual':<20} {'Segmento':<15} {'Endereço Físico':<20} "
                       f"{'Página':<10} {'Frame':<10} {'Offset':<10} {'TLB Hit':<10} {'Page Fault':<10}\n")
                f.write("-" * 80 + "\n")
                
                for i, trans in enumerate(translations, 1):
                    virtual_addr = trans.get('virtual_address', 'N/A')
                    segment = trans.get('segment', 'N/A')
                    physical_addr = trans.get('physical_address', 'N/A')
                    page_num = trans.get('page_number', 'N/A')
                    frame_num = trans.get('frame_number', 'N/A')
                    offset = trans.get('offset', 'N/A')
                    tlb_hit = 'Sim' if trans.get('tlb_hit', False) else 'Não'
                    page_fault = 'Sim' if trans.get('page_fault', False) else 'Não'
                    
                    f.write(f"{virtual_addr:<20} {segment:<15} {physical_addr:<20} "
                           f"{page_num:<10} {frame_num:<10} {offset:<10} {tlb_hit:<10} {page_fault:<10}\n")
                
                f.write("\n")
                
                # Seção 2: Estatísticas
                f.write("SEÇÃO 2: ESTATÍSTICAS\n")
                f.write("-" * 80 + "\n")
                stats = self.mmu.get_statistics()
                f.write(f"Total de traduções: {stats['total_translations']}\n")
                f.write(f"Page faults: {stats['page_faults']}\n")
                f.write(f"Taxa de page faults: {stats['page_fault_rate']*100:.2f}%\n")
                f.write(f"\nTLB:\n")
                f.write(f"  Hits: {stats['tlb']['hits']}\n")
                f.write(f"  Misses: {stats['tlb']['misses']}\n")
                f.write(f"  Taxa de hits: {stats['tlb']['hit_rate']*100:.2f}%\n")
                f.write(f"  Taxa de misses: {stats['tlb']['miss_rate']*100:.2f}%\n")
                f.write(f"  Tamanho atual: {stats['tlb']['size']}/{stats['tlb']['max_size']}\n")
                f.write(f"\nMemória Física:\n")
                f.write(f"  Total de frames: {stats['physical_memory']['num_frames']}\n")
                f.write(f"  Frames livres: {stats['physical_memory']['free_frames']}\n")
                f.write(f"  Frames usados: {stats['physical_memory']['used_frames']}\n")
                f.write(f"\nTabela de Páginas:\n")
                f.write(f"  Total de páginas: {stats['page_table']['num_pages']}\n")
                f.write(f"  Entradas válidas: {stats['page_table']['valid_entries']}\n")
                f.write("\n")
                
                # Seção 3: Conteúdo da TLB
                f.write("SEÇÃO 3: CONTEÚDO DA TLB\n")
                f.write("-" * 80 + "\n")
                tlb_contents = self.mmu.get_tlb_contents()
                if tlb_contents:
                    f.write(f"{'Página Virtual':<20} {'Frame Físico':<20}\n")
                    f.write("-" * 80 + "\n")
                    for entry in tlb_contents:
                        vpage = entry.get('virtual_page', 'N/A')
                        frame = entry.get('frame', 'N/A')
                        f.write(f"{vpage:<20} {frame:<20}\n")
                else:
                    f.write("TLB vazia.\n")
                f.write("\n")
                
                # Seção 4: Conteúdo da Tabela de Páginas
                f.write("SEÇÃO 4: CONTEÚDO DA TABELA DE PÁGINAS\n")
                f.write("-" * 80 + "\n")
                f.write("(Valores -1 indicam entradas livres/inválidas)\n")
                f.write("-" * 80 + "\n")
                page_table_contents = self.mmu.get_page_table_contents()
                
                # Agrupa em linhas de 10 colunas para facilitar leitura
                entries_per_line = 10
                for i in range(0, len(page_table_contents), entries_per_line):
                    chunk = page_table_contents[i:i+entries_per_line]
                    indices = [str(j) for j in range(i, min(i+entries_per_line, len(page_table_contents)))]
                    values = [str(v) for v in chunk]
                    
                    f.write(f"Páginas {i:4d}-{min(i+entries_per_line-1, len(page_table_contents)-1):4d}: ")
                    f.write(" ".join(f"{v:>6}" for v in values) + "\n")
                f.write("\n")
                
                # Seção 5: Conteúdo da Memória Física
                f.write("SEÇÃO 5: CONTEÚDO DA MEMÓRIA FÍSICA\n")
                f.write("-" * 80 + "\n")
                f.write("(Valores -1 indicam frames livres)\n")
                f.write("-" * 80 + "\n")
                physical_memory_contents = self.mmu.get_physical_memory_contents()
                
                # Agrupa em linhas de 10 colunas para facilitar leitura
                for i in range(0, len(physical_memory_contents), entries_per_line):
                    chunk = physical_memory_contents[i:i+entries_per_line]
                    values = [str(v) for v in chunk]
                    
                    f.write(f"Frames {i:4d}-{min(i+entries_per_line-1, len(physical_memory_contents)-1):4d}: ")
                    f.write(" ".join(f"{v:>6}" for v in values) + "\n")
                
                f.write("\n")
                f.write("=" * 80 + "\n")
                f.write("FIM DO RELATÓRIO\n")
                f.write("=" * 80 + "\n")
        
        except Exception as e:
            print(f"Erro ao escrever arquivo {file_path}: {e}")
            raise
    
    def process_addresses(self, addresses: List[int]) -> List[dict]:
        """
        Processa uma lista de endereços virtuais através da MMU.
        
        Args:
            addresses: Lista de endereços virtuais a serem traduzidos.
            
        Returns:
            Lista de dicionários com informações sobre cada tradução.
        """
        translations = []
        
        for virtual_address in addresses:
            # Traduz o endereço usando a MMU
            result = self.mmu.translate_address(virtual_address)
            
            # Adiciona o endereço virtual ao resultado
            result['virtual_address'] = virtual_address
            
            translations.append(result)
        
        return translations
    
    def process_file(self, input_file: str, output_file: str):
        """
        Processa um arquivo de entrada e gera um arquivo de saída completo.
        
        Args:
            input_file: Caminho para o arquivo de entrada com endereços virtuais.
            output_file: Caminho para o arquivo de saída com resultados.
        """
        # Lê endereços do arquivo de entrada
        addresses = self.read_addresses_from_file(input_file)
        
        if not addresses:
            print("Aviso: Nenhum endereço foi lido do arquivo de entrada.")
            return
        
        print(f"Processando {len(addresses)} endereços virtuais...")
        
        # Processa os endereços
        translations = self.process_addresses(addresses)
        
        # Escreve os resultados no arquivo de saída
        self.write_results_to_file(output_file, translations)
        
        print(f"Resultados escritos em: {output_file}")
        
        # Exibe estatísticas no console
        stats = self.mmu.get_statistics()
        print(f"\nEstatísticas:")
        print(f"  Total de traduções: {stats['total_translations']}")
        print(f"  Page faults: {stats['page_faults']} ({stats['page_fault_rate']*100:.2f}%)")
        print(f"  TLB hits: {stats['tlb']['hits']} ({stats['tlb']['hit_rate']*100:.2f}%)")
        print(f"  TLB misses: {stats['tlb']['misses']} ({stats['tlb']['miss_rate']*100:.2f}%)")

