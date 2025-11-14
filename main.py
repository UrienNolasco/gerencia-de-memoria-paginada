"""
Programa Principal - Simulador de Sistema de Gerência de Memória Paginada

Este programa implementa um simulador completo de gerenciamento de memória paginada
com TLB, tabela de páginas multinível, política LRU e FIFO.

Uso:
    python main.py [input_file] [output_file] [opções]

Exemplo:
    python main.py input/addresses.txt output/results.txt
"""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'src'))

from config import Config
from mmu import MemoryManagementUnit
from io_handler import IOHandler


def load_default_config() -> Config:
    """
    Carrega configuração padrão para o simulador.
    
    Retorna:
        Objeto Config com parâmetros padrão configurados.
    """
    config = Config()
    
    # Configuração padrão
    config.set_parameters(
        virtual_address_bits=16,      # Espaço virtual: 2^16 = 65536 endereços
        physical_memory_bits=14,      # Memória física: 2^14 = 16384 bytes
        page_size_bits=10,            # Tamanho da página: 2^10 = 1024 bytes
        tlb_size_bits=3,              # Tamanho da TLB: 2^3 = 8 entradas
        text_segment_bits=12,         # Segmento .text: 2^12 = 4096 bytes
        data_segment_bits=11,         # Segmento .data: 2^11 = 2048 bytes
        stack_segment_bits=12,        # Segmento .stack: 2^12 = 4096 bytes
        page_table_levels=1           # Tabela de páginas de 1 nível (pode ser 1, 2 ou 3)
    )
    
    return config


def load_config_from_args() -> Config:
    """
    Carrega configuração a partir de argumentos da linha de comando.
    
    Por enquanto, retorna configuração padrão.
    Futuramente, pode ser expandido para aceitar arquivo de configuração.
    
    Retorna:
        Objeto Config configurado.
    """
    return load_default_config()


def print_config_info(config: Config):
    """
    Exibe informações sobre a configuração do simulador.
    
    Args:
        config: Objeto Config com os parâmetros do sistema.
    """
    print("=" * 80)
    print("CONFIGURAÇÃO DO SIMULADOR")
    print("=" * 80)
    print(f"Espaço de endereços virtuais: 2^{config.virtual_address_bits} = {config.virtual_address_size} endereços")
    print(f"Memória física: 2^{config.physical_memory_bits} = {config.physical_memory_size} bytes")
    print(f"Tamanho da página: 2^{config.page_size_bits} = {config.page_size} bytes")
    print(f"Número de frames: {config.num_frames}")
    print(f"Tamanho da TLB: 2^{config.tlb_size_bits} = {config.tlb_size} entradas")
    print(f"Tabela de páginas: {config.page_table_levels} nível(is)")
    print(f"Segmento .text: 2^{config.text_segment_bits} = {2**config.text_segment_bits} bytes")
    print(f"Segmento .data: 2^{config.data_segment_bits} = {2**config.data_segment_bits} bytes")
    print(f"Segmento .stack: 2^{config.stack_segment_bits} = {2**config.stack_segment_bits} bytes")
    print(f"Segmento .bss: {config.calculate_bss_segment_bits()} bits (calculado)")
    print("=" * 80)
    print()


def list_test_files():
    """
    Lista os arquivos de teste disponíveis.
    
    Returns:
        Lista de tuplas (nome_arquivo, descricao)
    """
    test_files = [
        ('input/addresses.txt', 'Arquivo padrão com endereços variados'),
        ('input/test_basico_sequencial.txt', 'Caso Básico: Acessos sequenciais'),
        ('input/test_basico_repeticao.txt', 'Caso Básico: Repetição de mesmos endereços'),
        ('input/test_basico_tlb_hits.txt', 'Caso Básico: Muitos TLB hits'),
        ('input/test_extremo_thrashing.txt', 'Caso Extremo: Thrashing (excesso de page faults)'),
        ('input/test_extremo_circular.txt', 'Caso Extremo: Padrão circular (pior caso para LRU)'),
        ('input/test_extremo_tlb_thrashing.txt', 'Caso Extremo: TLB thrashing (muitas páginas diferentes)'),
        ('input/test_extremo_aleatorio.txt', 'Caso Extremo: Acessos aleatórios e esparsos'),
        ('input/test_extremo_limites_segmentos.txt', 'Caso Extremo: Endereços nos limites dos segmentos'),
    ]
    return test_files


def show_test_files_menu():
    """
    Exibe um menu com os arquivos de teste disponíveis.
    """
    print("=" * 80)
    print("ARQUIVOS DE TESTE DISPONÍVEIS")
    print("=" * 80)
    print()
    
    test_files = list_test_files()
    for i, (filename, description) in enumerate(test_files, 1):
        exists = "[OK]" if os.path.exists(filename) else "[X]"
        print(f"  {i}. {exists} {filename}")
        print(f"     {description}")
        print()
    
    print("=" * 80)
    print()


def main():
    """
    Função principal do programa.
    """
    input_file = 'input/addresses.txt'
    output_file = 'output/results.txt'
    
    # Parse de argumentos da linha de comando
    if len(sys.argv) > 1:
        # Se o primeiro argumento é '--list' ou '-l', lista os arquivos de teste
        if sys.argv[1] in ['--list', '-l', '--help', '-h']:
            show_test_files_menu()
            print("Uso: python main.py [arquivo_entrada] [arquivo_saida]")
            print("Exemplos:")
            print("  python main.py input/addresses.txt output/results.txt")
            print("  python main.py input/test_extremo_thrashing.txt output/thrashing.txt")
            print("  python main.py input/test_basico_sequencial.txt output/basico.txt")
            sys.exit(0)
        else:
            input_file = sys.argv[1]
    
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    
    # Exibe informações do programa
    print("=" * 80)
    print("SIMULADOR DE SISTEMA DE GERÊNCIA DE MEMÓRIA PAGINADA")
    print("=" * 80)
    print()
    print(f"Arquivo de entrada: {input_file}")
    print(f"Arquivo de saída: {output_file}")
    print()
    
    # Carrega configuração
    print("Carregando configuração...")
    config = load_config_from_args()
    
    # Valida configuração
    if not config.validate():
        print("ERRO: Configuração inválida!")
        print("Verifique os parâmetros do sistema.")
        sys.exit(1)
    
    # Exibe informações da configuração
    print_config_info(config)
    
    # Cria instância da MMU
    print("Inicializando MMU...")
    mmu = MemoryManagementUnit(config)
    print("MMU inicializada com sucesso!")
    print()
    
    # Cria handler de I/O
    io_handler = IOHandler(mmu)
    
    # Verifica se o arquivo de entrada existe
    if not os.path.exists(input_file):
        print(f"ERRO: Arquivo de entrada não encontrado: {input_file}")
        print()
        print("Deseja gerar endereços aleatórios para teste? (s/n): ", end='')
        try:
            resposta = input().strip().lower()
            if resposta == 's' or resposta == 'sim':
                print("\nGerando endereços aleatórios...")
                num_addresses = 100  # Padrão: 100 endereços
                addresses = io_handler.generate_random_addresses(
                    num_addresses,
                    min_address=0,
                    max_address=config.virtual_address_size - 1
                )
                
                # Salva endereços gerados no arquivo de entrada
                os.makedirs(os.path.dirname(input_file) if os.path.dirname(input_file) else '.', exist_ok=True)
                with open(input_file, 'w') as f:
                    f.write("# Endereços virtuais gerados automaticamente\n")
                    for addr in addresses:
                        f.write(f"{addr}\n")
                
                print(f"{len(addresses)} endereços gerados e salvos em {input_file}")
                print()
            else:
                print("Abortando execução.")
                sys.exit(1)
        except KeyboardInterrupt:
            print("\n\nExecução cancelada pelo usuário.")
            sys.exit(1)
    
    # Cria diretório de saída se não existir
    output_dir = os.path.dirname(output_file)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
    
    # Processa o arquivo de entrada e gera o arquivo de saída
    try:
        print("Iniciando processamento...")
        print()
        io_handler.process_file(input_file, output_file)
        print()
        print("=" * 80)
        print("PROCESSAMENTO CONCLUÍDO COM SUCESSO!")
        print("=" * 80)
        
    except KeyboardInterrupt:
        print("\n\nExecução cancelada pelo usuário.")
        sys.exit(1)
    except Exception as e:
        print(f"\nERRO durante o processamento: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()

