from calcularIntervalos import intervaloMedia, intervaloProporcao, intervaloVariancia
from compararHipoteses import testeMedia, testeDuasMedias, testeProporcao
from compararHipoteses import testeDuasProporcoes, testeVariancia, testeDuasVariancias
from planejarAmostra import erroTipoDois, tamanhoMinimoAmostra


if __name__ == "__main__":
    print("A. Intervalos de confianca")
    print("Média com variância conhecida", intervaloMedia(72, 36, 81, True))
    print("Média com variância desconhecida", intervaloMedia(72, 16, 81, False))
    print("Proporção com população finita", intervaloProporcao(42, 80, 0.95, 400))
    print("Variância", intervaloVariancia(16, 18))

    print("\nB. Testes de hipóteses")
    print("Uma média", testeMedia(52, 50, 20, 16, False, alternativa="direita"))
    print("Duas médias com variâncias conhecidas", testeDuasMedias(74, 70, 32, 36, 64, 81, True))
    print("Duas médias com variâncias amostrais", testeDuasMedias(74, 70, 14, 17, 64, 121, False))
    print("Uma proporção", testeProporcao(46, 100, 0.55, alternativa="esquerda"))
    print("Duas proporções", testeDuasProporcoes(35, 50, 28, 55))
    print("Uma variância", testeVariancia(18, 12, 20, alternativa="direita"))
    print("Duas variancias", testeDuasVariancias(18, 20, 11, 17))

    print("\nC. Erro tipo II e tamanho da amostra")
    tamanhoAmostra = tamanhoMinimoAmostra(127, 120, 10, 0.05, 0.10, "esquerda")
    beta = erroTipoDois(127, 120, 10, tamanhoAmostra, "esquerda", 0.05)
    print("Tamanho mínimo da amostra", tamanhoAmostra)
    print("Beta para esse tamanho", round(beta, 4))
