import sys
import os
import filecmp   # Para comparar ficheiros byte a byte

from compressor   import comprimir
from decompressor import descomprimir
from huffman_tree import calcular_frequencias, construir_arvore, gerar_codigos, imprimir_arvore


# FUNÇÕES DE APRESENTAÇÃO (interface visual no terminal)

def linha_separadora(char="─", largura=55):
    """Imprime uma linha separadora visual no terminal."""
    print("  " + char * largura)


def cabecalho_app():
    """Imprime o cabeçalho/banner da aplicação."""
    print()
    linha_separadora("═")
    print("  ██╗  ██╗██╗   ██╗███████╗███████╗███╗   ███╗ █████╗ ███╗   ██╗")
    print("  ██║  ██║██║   ██║██╔════╝██╔════╝████╗ ████║██╔══██╗████╗  ██║")
    print("  ███████║██║   ██║█████╗  █████╗  ██╔████╔██║███████║██╔██╗ ██║")
    print("  ██╔══██║██║   ██║██╔══╝  ██╔══╝  ██║╚██╔╝██║██╔══██║██║╚██╗██║")
    print("  ██║  ██║╚██████╔╝██║     ██║     ██║ ╚═╝ ██║██║  ██║██║ ╚████║")
    print("  ╚═╝  ╚═╝ ╚═════╝ ╚═╝     ╚═╝     ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝")
    linha_separadora()
    print("       Compressor de Arquivos – Algoritmo de Huffman")
    print("       Sistemas Multimédia | Universidade do Mindelo")
    linha_separadora("═")
    print()


def mostrar_ajuda():
    """Mostra as instruções de utilização da aplicação."""
    print("\n  UTILIZAÇÃO:")
    linha_separadora()
    print("  python main.py comprimir    <entrada.txt>  <saida.huf>")
    print("  python main.py descomprimir <entrada.huf>  <saida.txt>")
    print("  python main.py info         <ficheiro.huf>")
    print("  python main.py demo")
    print("  python main.py --ajuda")
    linha_separadora()
    print()
    print("  DESCRIÇÃO DOS COMANDOS:")
    print()
    print("   comprimir    Comprime um ficheiro .txt para o formato .huf")
    print("                usando o Algoritmo de Huffman.")
    print()
    print("   descomprimir Descomprime um ficheiro .huf e recupera o")
    print("                conteúdo original.")
    print()
    print("   info         Mostra informações sobre um ficheiro .huf")
    print("                (frequências, códigos, tamanho, etc.)")
    print()
    print("   demo         Executa uma demonstração completa com texto")
    print("                de exemplo, sem precisar de ficheiros.")
    print()
    print("  EXEMPLOS:")
    print()
    print("   python main.py comprimir relatorio.txt relatorio.huf")
    print("   python main.py descomprimir relatorio.huf relatorio_orig.txt")
    print("   python main.py info relatorio.huf")
    print()


def mostrar_estatisticas_compressao(stats):
    """Formata e apresenta as estatísticas de compressão no terminal."""
    print()
    linha_separadora()
    print("  📊 ESTATÍSTICAS DE COMPRESSÃO")
    linha_separadora()
    print(f"  Tamanho original  : {stats['tamanho_original']:>10} bytes  ({stats['tamanho_original']/1024:.2f} KB)")
    print(f"  Tamanho comprimido: {stats['tamanho_comprimido']:>10} bytes  ({stats['tamanho_comprimido']/1024:.2f} KB)")
    linha_separadora("·")
    print(f"  Redução           : {stats['taxa_reducao']:>9.1f} %")
    print(f"  Rácio             : {stats['racio']:>9.2f} x  (original / comprimido)")
    print(f"  Símbolos únicos   : {stats['num_simbolos']:>10}")
    print(f"  Total de bits     : {stats['total_bits']:>10}")
    print(f"  Padding           : {stats['padding']:>10} bit(s)")
    print(f"  Tempo             : {stats['tempo']:>9.4f} s")
    linha_separadora()

    # Avaliação qualitativa da compressão
    if stats['taxa_reducao'] > 60:
        print("  ✅ Excelente compressão! (texto muito repetitivo)")
    elif stats['taxa_reducao'] > 35:
        print("  ✅ Boa compressão! (resultado típico para texto natural)")
    elif stats['taxa_reducao'] > 10:
        print("  ⚠️  Compressão moderada. (texto com símbolos variados)")
    else:
        print("  ℹ️  Compressão baixa. (texto ou dados muito variados)")
    print()


def mostrar_estatisticas_descompressao(stats, ficheiro_original=None, ficheiro_recuperado=None):
    """Formata e apresenta as estatísticas de descompressão no terminal."""
    print()
    linha_separadora()
    print("  📊 ESTATÍSTICAS DE DESCOMPRESSÃO")
    linha_separadora()
    print(f"  Tamanho comprimido : {stats['tamanho_comprimido']:>10} bytes")
    print(f"  Tamanho recuperado : {stats['tamanho_recuperado']:>10} bytes  ({stats['tamanho_recuperado']/1024:.2f} KB)")
    print(f"  Símbolos únicos    : {stats['num_simbolos']:>10}")
    print(f"  Total de bits lidos: {stats['total_bits']:>10}")
    print(f"  Caracteres recuper.: {stats['caracteres']:>10}")
    print(f"  Tempo              : {stats['tempo']:>9.4f} s")
    linha_separadora()

    # Se temos ambos os ficheiros, verifica a integridade comparando-os
    if ficheiro_original and ficheiro_recuperado:
        if os.path.exists(ficheiro_original) and os.path.exists(ficheiro_recuperado):
            identicos = filecmp.cmp(ficheiro_original, ficheiro_recuperado, shallow=False)
            if identicos:
                print("  ✅ INTEGRIDADE CONFIRMADA: ficheiro recuperado é idêntico ao original!")
            else:
                print("  ❌ ATENÇÃO: o ficheiro recuperado difere do original!")
    print()


# COMANDO: INFO - Mostra informações detalhadas sobre um ficheiro .huf

def comando_info(caminho_huf):
    """
    Lê um ficheiro .huf e apresenta informações detalhadas:
    tabela de frequências, códigos de Huffman, e estrutura da árvore.

    Parâmetro: 
        caminho_huf (str): Caminho para o ficheiro .huf.
    """
    import struct
    from decompressor import ler_cabecalho

    if not os.path.exists(caminho_huf):
        print(f"\n  ❌ Erro: Ficheiro '{caminho_huf}' não encontrado.")
        return

    print(f"\n  📁 Ficheiro: {caminho_huf}")
    print(f"  Tamanho  : {os.path.getsize(caminho_huf)} bytes")
    linha_separadora()

    # Lê o cabeçalho para obter as frequências
    with open(caminho_huf, 'rb') as f:
        frequencias = ler_cabecalho(f)
        padding = struct.unpack('>B', f.read(1))[0]
        tamanho_dados = len(f.read())

    # Reconstrói a árvore e gera os códigos
    raiz = construir_arvore(frequencias)
    codigos = gerar_codigos(raiz)

    # Calcula bits totais
    total_bits = tamanho_dados * 8 - padding

    print(f"  Padding             : {padding} bit(s)")
    print(f"  Bytes de dados      : {tamanho_dados}")
    print(f"  Bits de dados reais : {total_bits}")
    print(f"  Símbolos únicos     : {len(frequencias)}")
    linha_separadora()

    # Tabela de frequências e códigos ordenada por frequência (maior primeiro)
    print(f"\n  {'Símbolo':<12} {'Frequência':>12}   {'Código Huffman'}")
    linha_separadora("·")
    for simbolo, codigo in sorted(codigos.items(), key=lambda x: -frequencias[x[0]]):
        simbolo_repr = repr(simbolo).ljust(10)
        print(f"  {simbolo_repr:<12} {frequencias[simbolo]:>12}   {codigo}")

    # Opção de mostrar a árvore completa
    print()
    resposta = input("  Deseja ver a estrutura da Árvore de Huffman? (s/n): ").strip().lower()
    if resposta == 's':
        print()
        imprimir_arvore(raiz)
    print()


# COMANDO: DEMO - Executa uma demonstração sem necessidade de ficheiros externos

def comando_demo():
    """
    Executa uma demonstração completa do compressor com um texto
    de exemplo embutido. Não requer ficheiros externos.
    Cria ficheiros temporários, comprime, descomprime e verifica.
    """
    print()
    linha_separadora("═")
    print("  🎓 MODO DEMONSTRAÇÃO – Algoritmo de Huffman")
    linha_separadora("═")

    # Texto de demonstração com distribuição variada de caracteres
    texto_demo = .strip()
    
    # Cria ficheiros temporários para a demonstração
    ficheiro_entrada  = "demo_entrada.txt"
    ficheiro_comprimido = "demo_comprimido.huf"
    ficheiro_saida    = "demo_saida_recuperada.txt"

    # Escreve o texto de demonstração num ficheiro
    with open(ficheiro_entrada, 'w', encoding='utf-8') as f:
        f.write(texto_demo)

    print(f"\n  Texto de demonstração ({len(texto_demo)} caracteres):")
    linha_separadora("·")
    # Mostra apenas as primeiras 3 linhas do texto
    for linha in texto_demo.split('\n')[:3]:
        print(f"  {linha}")
    print("  ...")
    linha_separadora("·")

    # Calcular e mostrar frequências 
    frequencias = calcular_frequencias(texto_demo)
    raiz = construir_arvore(frequencias)
    codigos = gerar_codigos(raiz)

    print(f"\n  Símbolos únicos no texto: {len(frequencias)}")
    print(f"\n  Top 8 símbolos mais frequentes:")
    print(f"  {'Símbolo':<12} {'Freq':>6}   {'Código':<15}  Comprimento")
    linha_separadora("·")

    top8 = sorted(frequencias.items(), key=lambda x: -x[1])[:8]
    for simbolo, freq in top8:
        codigo = codigos[simbolo]
        print(f"  {repr(simbolo):<12} {freq:>6}   {codigo:<15}  {len(codigo)} bit(s)")

    # Comprimir 
    print("\n  ► A comprimir...")
    stats_comp = comprimir(ficheiro_entrada, ficheiro_comprimido)
    mostrar_estatisticas_compressao(stats_comp)

    # Descomprimir 
    print("  ► A descomprimir...")
    stats_decomp = descomprimir(ficheiro_comprimido, ficheiro_saida)
    mostrar_estatisticas_descompressao(stats_decomp, ficheiro_entrada, ficheiro_saida)

    # Verificar integridade 
    with open(ficheiro_saida, 'r', encoding='utf-8') as f:
        texto_recuperado = f.read()

    if texto_demo == texto_recuperado:
        print("  ✅ VERIFICAÇÃO PASSOU: o texto recuperado é 100% idêntico ao original!")
    else:
        print("  ❌ ERRO: O texto recuperado difere do original!")

    # Limpar ficheiros temporários
    for f in [ficheiro_entrada, ficheiro_comprimido, ficheiro_saida]:
        if os.path.exists(f):
            os.remove(f)

    print("\n  (Ficheiros temporários da demonstração apagados)")
    linha_separadora("═")
    print()


# PONTO DE ENTRADA PRINCIPAL

def main():
    """
    Função principal. Analisa os argumentos da linha de comandos
    e chama a função adequada.
    """
    cabecalho_app()

    # Sem argumentos ou pedido de ajuda
    if len(sys.argv) < 2 or sys.argv[1] in ('--ajuda', '-h', '--help'):
        mostrar_ajuda()
        sys.exit(0)

    comando = sys.argv[1].lower()

    # COMANDO: demo 
    if comando == 'demo':
        comando_demo()

    # COMANDO: comprimir 
    elif comando == 'comprimir':
        if len(sys.argv) < 4:
            print("  ❌ Uso: python main.py comprimir <entrada.txt> <saida.huf>")
            sys.exit(1)

        caminho_entrada = sys.argv[2]
        caminho_saida   = sys.argv[3]

        print(f"  📦 A COMPRIMIR: {caminho_entrada} → {caminho_saida}")
        linha_separadora()

        try:
            stats = comprimir(caminho_entrada, caminho_saida)
            mostrar_estatisticas_compressao(stats)
            print(f"  ✅ Ficheiro comprimido guardado em: {caminho_saida}")
        except FileNotFoundError as e:
            print(f"\n  ❌ Erro: {e}")
            sys.exit(1)
        except ValueError as e:
            print(f"\n  ❌ Erro: {e}")
            sys.exit(1)

    # COMANDO: descomprimir 
    elif comando == 'descomprimir':
        if len(sys.argv) < 4:
            print("  ❌ Uso: python main.py descomprimir <entrada.huf> <saida.txt>")
            sys.exit(1)

        caminho_entrada = sys.argv[2]
        caminho_saida   = sys.argv[3]

        print(f"  📂 A DESCOMPRIMIR: {caminho_entrada} → {caminho_saida}")
        linha_separadora()

        try:
            stats = descomprimir(caminho_entrada, caminho_saida)
            mostrar_estatisticas_descompressao(stats)
            print(f"  ✅ Ficheiro recuperado guardado em: {caminho_saida}")
        except FileNotFoundError as e:
            print(f"\n  ❌ Erro: {e}")
            sys.exit(1)
        except ValueError as e:
            print(f"\n  ❌ Erro: {e}")
            sys.exit(1)

    # COMANDO: info 
    elif comando == 'info':
        if len(sys.argv) < 3:
            print("  ❌ Uso: python main.py info <ficheiro.huf>")
            sys.exit(1)

        comando_info(sys.argv[2])

    # COMANDO desconhecido 
    else:
        print(f"  ❌ Comando desconhecido: '{comando}'")
        mostrar_ajuda()
        sys.exit(1)


# Garante que main() só é chamada quando este ficheiro é executado diretamente.
# Se for importado como módulo, main() não é chamada automaticamente.
if __name__ == '__main__':
    main()
