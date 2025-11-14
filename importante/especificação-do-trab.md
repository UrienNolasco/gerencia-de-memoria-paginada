# Sistemas Operacionais - Trabalho 2
O segundo trabalho da disciplina consiste na implementação de um simulador de um sistema de gerência de memória paginada de um sistema operacional.

O seu simulador deve receber como entrada uma sequência de endereços virtuais e apresentar como saída os endereços físicos (mais detalhes adiante). Nesse sistema de gerência de memória é definida uma TLB, e espera-se que não existam referências de endereços virtuais não possam ser mapeadas (ou seja, que causariam uma falha de acesso). Qualquer linguagem de programação poderá ser utilizada para o desenvolvimento do trabalho.

São definidos os seguintes parâmetros para a implementação do simulador do sistema de gerência de memória:
a) Configuração da TLB: número de entradas na TLB (em bits, 2^n, entre 0 e 64 entradas);
b) Configuração da memória: tamanho do espaço de endereços virtuais (em bits, 2^n), tamanho da memória física (em bits, 2^n) e tamanho da página (em bits, 2^n). Essa configuração deve ser definida de forma parametrizável, sendo que o espaço de endereços virtuais deve ser maior ou igual ao tamanho da memória física;
c) Segmentos: tamanho do segmento .text (em bits, 2^n), tamanho do segmento data e tamanho do segmento .stack. O tamanho do segmento .bss será calculado com base no tamanho dos outros segmentos.
d)Estruturas de dados: tabela de páginas (1 nível, 2 níveis ou 3 níveis) e um vetor de inteiros representando a memória física (o número de elementos corresponde ao número de molduras);
e)Referências mapeadas para uma mesma moldura deverão ser representadas pela mesma posição do vetor que representa as molduras, ou seja, devem substituir um valor anterior
f)O vetor que representa as molduras da memória física deve ser inicializado com -1 (ou seja, molduras estão todas livres) e deve ser preenchido sob demanda;
g)A tabela de páginas deve ser inicializada com valores -1 (ou seja, as entradas estão todas livres) e deve ser preenchida sob demanda;
h)Caso a memória física esteja lotada, o programa deverá utilizar uma estratégia LRU para substituição. Para isso, deve-se guardar a informação sobre o momento em que ocorrer um acesso associado à moldura;
i) A TLB deverá armazenar as traduções mais recentes, evitando acesso à tabela de páginas. Caso uma tradução não seja encontrada na TLB, a tabela de páginas deverá ser consultada e uma entrada adicionada à TLB. Caso a TLB esteja lotada, as entradas mais antigas adicionadas deverão ser substituídas.

A tabela de páginas deve ser implementada com 1 nível, 2 níveis ou 3 níveis, sendo essa uma opção de configuração do programa. A entrada de dados para o simulador consiste em uma sequência de endereços virtuais, que podem ser gerados aleatoriamente e devem ser lidos pelo simulador a partir de um arquivo. O valor dos endereços deve ser entre 0 e 2^n-1, de acordo com o tamanho do espaço de endereços virtuais de um processo.

A saída a ser gerada consiste em uma sequência de endereços virtuais e o segmento acessado, endereços físicos gerados em função do mapeamento virtual físico (satisfeito via TLB ou tabela de páginas), o conteúdo da tabela de páginas e o conteúdo da memória física (contendo um valor -1 ou um endereço, para moldura não usada ou usada). A saída deve ser colocada em um arquivo.

# Linguagem
- Python.