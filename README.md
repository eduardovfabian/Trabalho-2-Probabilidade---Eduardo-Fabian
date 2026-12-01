# Trabalho II de Probabilidade e Estatística

Aqui estão os códigos dos intervalos de confiança, dos testes de hipóteses e do cálculo do erro tipo II e do tamanho da amostra.

## Como rodar

Com Python 3 instalado, abra o terminal na pasta dos arquivos e rode os comandos abaixo.

```bash
python -m pip install scipy
python rodarExemplos.py
```

O SciPy é usado para consultar as distribuições e fazer os testes exatos de proporção. Os exemplos abaixo também podem ser chamados em outro script na mesma pasta. Passe confiança, significância e proporções em decimal. Por exemplo, use `0.95` para 95% e `0.05` para 5%. Se a função pedir variância, passe o desvio padrão ao quadrado.

## Intervalos de confiança

As funções ficam em `calcularIntervalos.py`. O retorno traz a estimativa pontual, os dois limites, a distribuição usada e as margens de erro. A `margemErro` é a maior distância da estimativa até um dos limites. Para ver as distâncias de cada lado, use `margemInferior` e `margemSuperior`.

```python
from calcularIntervalos import intervaloMedia, intervaloProporcao, intervaloVariancia

print(intervaloMedia(mediaAmostral=72, tamanhoAmostra=36, variancia=81,
                     varianciaConhecida=True, nivelConfianca=0.95))
print(intervaloMedia(mediaAmostral=72, tamanhoAmostra=16, variancia=81,
                     varianciaConhecida=False))
print(intervaloProporcao(sucessos=42, tamanhoAmostra=80, tamanhoPopulacao=400))
print(intervaloVariancia(varianciaAmostral=16, tamanhoAmostra=18))
```

A confiança padrão é 95%. Para uma média, o código usa Z se a variância populacional for conhecida ou se `n > 30`. Com variância amostral e `n <= 30`, usa t de Student. Para o intervalo da variância, usa qui-quadrado.

Informe `tamanhoPopulacao` quando a amostra for sem reposição. Se `N < 20*n`, o erro padrão da aproximação normal recebe a correção para população finita. No intervalo de proporção, se houver até 5 sucessos ou até 5 fracassos, o código usa um intervalo exato. Quando a correção finita se aplica, o intervalo exato é hipergeométrico. Nos demais casos de contagem pequena, é binomial.

## Testes de hipóteses

As funções ficam em `compararHipoteses.py`. Você informa o valor de referência de H0 quando ele é um parâmetro do teste e escolhe o sentido de H1 com `alternativa`. Use `"esquerda"` para menor, `"direita"` para maior ou `"bilateral"` para diferente. O padrão é bilateral com 5% de significância. Cada chamada devolve H0, H1, a estatística do teste, o p-valor, a distribuição e a conclusão.

```python
from compararHipoteses import testeMedia, testeDuasMedias, testeProporcao
from compararHipoteses import testeDuasProporcoes, testeVariancia, testeDuasVariancias

print(testeMedia(52, 50, 20, 16, varianciaConhecida=False,
                 alternativa="direita", significancia=0.01))
print(testeDuasMedias(74, 70, 32, 36, 64, 81, varianciasConhecidas=True))
print(testeDuasMedias(74, 70, 14, 17, 64, 81, varianciasConhecidas=False,
                      varianciasIguais=True))
print(testeDuasMedias(74, 70, 14, 17, 64, 121, varianciasConhecidas=False))
print(testeProporcao(46, 100, 0.55, alternativa="esquerda"))
print(testeDuasProporcoes(35, 50, 28, 55))
print(testeVariancia(18, 12, 20, alternativa="direita"))
print(testeDuasVariancias(18, 20, 11, 17))
```

- `testeMedia` recebe a média da amostra, a média de H0, o tamanho e a variância. A escolha entre Z e t segue a mesma regra do intervalo de uma média.
- `testeDuasMedias` recebe as duas médias, os dois tamanhos e as duas variâncias, sempre na ordem dos grupos. A diferença de H0 vale zero por padrão e pode ser alterada com `diferencaNula`. Usa Z com variâncias conhecidas, t com variância combinada se elas forem desconhecidas e consideradas iguais, ou t de Welch se forem consideradas diferentes.
- `testeProporcao` recebe sucessos, tamanho e proporção de H0. `testeDuasProporcoes` recebe sucessos e tamanho de cada grupo e testa a igualdade das proporções. Os dois usam Z quando as contagens esperadas de sucessos e fracassos passam de 5 em cada grupo. Para contagens menores, usam binomial exata e Fisher, respectivamente.
- `testeVariancia` recebe a variância amostral, a variância de H0 e o tamanho da amostra. Usa qui-quadrado. `testeDuasVariancias` recebe a variância e o tamanho de cada grupo e usa F para testar se as variâncias são iguais.

As comparações são entre amostras independentes. Para os procedimentos com médias e amostras pequenas, assume-se população normal. Os procedimentos com variâncias também pressupõem normalidade.

## Erro tipo II e tamanho da amostra

Em `planejarAmostra.py`, as duas funções usam o teste Z de uma média com desvio padrão populacional conhecido. `erroTipoDois` recebe o tamanho da amostra e calcula a chance de não rejeitar H0 quando a média é a informada em H1. `tamanhoMinimoAmostra` recebe o beta máximo e devolve o menor tamanho que atende esse limite.

```python
from planejarAmostra import erroTipoDois, tamanhoMinimoAmostra

tamanho = tamanhoMinimoAmostra(mediaNula=127, mediaReal=120, desvioPadrao=10,
                              alfa=0.05, beta=0.10, alternativa="esquerda")
print(tamanho)
print(erroTipoDois(127, 120, 10, tamanho, alternativa="esquerda", alfa=0.05))
```

Com esses dados, a amostra mínima é de 18 lâmpadas e o erro tipo II fica em torno de 9,3%.
