from math import isfinite, sqrt
from scipy.stats import binomtest, chi2, f, norm, t
from scipy.stats import fisher_exact as fisherExato

from funcoesAuxiliares import calcularProporcao, distribuicaoMedia, sinalAlternativa
from funcoesAuxiliares import validarAmostra, validarPositivo, validarProbabilidade


def resultadoTeste(parametro, valorNulo, alternativa, significancia,
                   estatisticaTeste, pValor, nomeDistribuicao):
    validarProbabilidade(significancia, "O nível de significância")
    sinal = sinalAlternativa(alternativa)
    if not isfinite(estatisticaTeste):
        raise ValueError("A estatística do teste deve ser finita. Confira os dados informados.")
    if pValor <= significancia:
        conclusao = "Rejeita H0."
    else:
        conclusao = "Não rejeita H0."
    return {
        "hipoteseNula": f"{parametro} = {valorNulo}",
        "hipoteseAlternativa": f"{parametro} {sinal} {valorNulo}",
        "estatisticaTeste": float(estatisticaTeste),
        "pValor": float(pValor),
        "distribuicao": nomeDistribuicao,
        "conclusao": conclusao
    }


def testeContinuo(parametro, valorNulo, alternativa, significancia,
                  estatisticaTeste, distribuicao, nomeDistribuicao):
    sinal = sinalAlternativa(alternativa)
    if sinal == "<":
        pValor = distribuicao.cdf(estatisticaTeste)
    elif sinal == ">":
        pValor = distribuicao.sf(estatisticaTeste)
    else:
        esquerda = distribuicao.cdf(estatisticaTeste)
        direita = distribuicao.sf(estatisticaTeste)
        pValor = 2 * min(esquerda, direita)
    return resultadoTeste(parametro, valorNulo, alternativa, significancia,
                          estatisticaTeste, pValor, nomeDistribuicao)


def testeMedia(mediaAmostral, mediaNula, tamanhoAmostra, variancia,
              varianciaConhecida, alternativa="bilateral", significancia=0.05):
    validarAmostra(tamanhoAmostra, 1 if varianciaConhecida else 2)
    validarPositivo(variancia, "A variância")
    distribuicao, nomeDistribuicao = distribuicaoMedia(tamanhoAmostra, varianciaConhecida)
    estatisticaTeste = (mediaAmostral - mediaNula) / sqrt(variancia / tamanhoAmostra)
    return testeContinuo("mu", mediaNula, alternativa, significancia,
                         estatisticaTeste, distribuicao, nomeDistribuicao)


def testeDuasMedias(mediaPrimeira, mediaSegunda, tamanhoPrimeira, tamanhoSegunda,
                   varianciaPrimeira, varianciaSegunda, varianciasConhecidas,
                   varianciasIguais=False, diferencaNula=0,
                   alternativa="bilateral", significancia=0.05):
    minimo = 1 if varianciasConhecidas else 2
    validarAmostra(tamanhoPrimeira, minimo)
    validarAmostra(tamanhoSegunda, minimo)
    validarPositivo(varianciaPrimeira, "A primeira variância")
    validarPositivo(varianciaSegunda, "A segunda variância")
    parcelaPrimeira = varianciaPrimeira / tamanhoPrimeira
    parcelaSegunda = varianciaSegunda / tamanhoSegunda
    if varianciasConhecidas:
        erroPadrao = sqrt(parcelaPrimeira + parcelaSegunda)
        distribuicao = norm
        nomeDistribuicao = "Z"
    elif varianciasIguais:
        grausLiberdade = tamanhoPrimeira + tamanhoSegunda - 2
        somaQuadrados = ((tamanhoPrimeira - 1) * varianciaPrimeira
                         + (tamanhoSegunda - 1) * varianciaSegunda)
        varianciaCombinada = somaQuadrados / grausLiberdade
        erroPadrao = sqrt(varianciaCombinada * (1 / tamanhoPrimeira + 1 / tamanhoSegunda))
        distribuicao = t(grausLiberdade)
        nomeDistribuicao = "t de Student (variâncias iguais)"
    else:
        erroPadrao = sqrt(parcelaPrimeira + parcelaSegunda)
        numerador = (parcelaPrimeira + parcelaSegunda) ** 2
        denominador = (parcelaPrimeira ** 2 / (tamanhoPrimeira - 1)
                       + parcelaSegunda ** 2 / (tamanhoSegunda - 1))
        grausLiberdade = numerador / denominador
        distribuicao = t(grausLiberdade)
        nomeDistribuicao = "t de Student (Welch)"
    estatisticaTeste = (mediaPrimeira - mediaSegunda - diferencaNula) / erroPadrao
    return testeContinuo("mu1 - mu2", diferencaNula, alternativa, significancia,
                         estatisticaTeste, distribuicao, nomeDistribuicao)


def alternativaExata(alternativa):
    sinalAlternativa(alternativa)
    if alternativa == "esquerda":
        return "less"
    if alternativa == "direita":
        return "greater"
    return "two-sided"


def contagensSuficientes(tamanhoAmostra, proporcao):
    limite = 5 / tamanhoAmostra
    return limite < proporcao < 1 - limite


def testeProporcao(sucessos, tamanhoAmostra, proporcaoNula,
                  alternativa="bilateral", significancia=0.05):
    proporcao = calcularProporcao(sucessos, tamanhoAmostra)
    if not 0 <= proporcaoNula <= 1:
        raise ValueError("A proporção de H0 deve estar entre 0 e 1.")
    if contagensSuficientes(tamanhoAmostra, proporcaoNula):
        erroPadrao = sqrt(proporcaoNula * (1 - proporcaoNula) / tamanhoAmostra)
        estatisticaTeste = (proporcao - proporcaoNula) / erroPadrao
        return testeContinuo("p", proporcaoNula, alternativa, significancia,
                             estatisticaTeste, norm, "Z")
    teste = binomtest(sucessos, tamanhoAmostra, proporcaoNula, alternativaExata(alternativa))
    return resultadoTeste("p", proporcaoNula, alternativa, significancia,
                          proporcao, teste.pvalue, "Binomial exata")


def testeDuasProporcoes(sucessosPrimeira, tamanhoPrimeira, sucessosSegunda, tamanhoSegunda,
                       alternativa="bilateral", significancia=0.05):
    proporcaoPrimeira = calcularProporcao(sucessosPrimeira, tamanhoPrimeira)
    proporcaoSegunda = calcularProporcao(sucessosSegunda, tamanhoSegunda)
    proporcaoCombinada = (sucessosPrimeira + sucessosSegunda) / (tamanhoPrimeira + tamanhoSegunda)
    if (contagensSuficientes(tamanhoPrimeira, proporcaoCombinada)
            and contagensSuficientes(tamanhoSegunda, proporcaoCombinada)):
        erroPadrao = sqrt(proporcaoCombinada * (1 - proporcaoCombinada)
                          * (1 / tamanhoPrimeira + 1 / tamanhoSegunda))
        estatisticaTeste = (proporcaoPrimeira - proporcaoSegunda) / erroPadrao
        return testeContinuo("p1 - p2", 0, alternativa, significancia,
                             estatisticaTeste, norm, "Z")
    tabela = [
        [sucessosPrimeira, tamanhoPrimeira - sucessosPrimeira],
        [sucessosSegunda, tamanhoSegunda - sucessosSegunda]
    ]
    teste = fisherExato(tabela, alternativaExata(alternativa))
    return resultadoTeste("p1 - p2", 0, alternativa, significancia,
                          proporcaoPrimeira - proporcaoSegunda, teste[1], "Exato de Fisher")


def testeVariancia(varianciaAmostral, varianciaNula, tamanhoAmostra,
                  alternativa="bilateral", significancia=0.05):
    validarAmostra(tamanhoAmostra, 2)
    validarPositivo(varianciaAmostral, "A variância amostral")
    validarPositivo(varianciaNula, "A variância de H0")
    grausLiberdade = tamanhoAmostra - 1
    estatisticaTeste = grausLiberdade * varianciaAmostral / varianciaNula
    return testeContinuo("sigma²", varianciaNula, alternativa, significancia,
                         estatisticaTeste, chi2(grausLiberdade), "Qui-quadrado")


def testeDuasVariancias(varianciaPrimeira, tamanhoPrimeira, varianciaSegunda, tamanhoSegunda,
                       alternativa="bilateral", significancia=0.05):
    validarAmostra(tamanhoPrimeira, 2)
    validarAmostra(tamanhoSegunda, 2)
    validarPositivo(varianciaPrimeira, "A primeira variância")
    validarPositivo(varianciaSegunda, "A segunda variância")
    estatisticaTeste = varianciaPrimeira / varianciaSegunda
    distribuicao = f(tamanhoPrimeira - 1, tamanhoSegunda - 1)
    return testeContinuo("sigma1² / sigma2²", 1, alternativa, significancia,
                         estatisticaTeste, distribuicao, "F")
