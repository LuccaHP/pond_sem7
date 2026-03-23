from behave import given, when, then
from unittest.mock import MagicMock


class ServiceUnavailableError(Exception):
    pass


CATALOGO_TOP_10 = [
    {"titulo": f"Top Titulo {i}", "genero": "Variado", "score": round(9.0 - i * 0.1, 1)}
    for i in range(10)
]

RECOMENDACOES_SCIFI = [
    {"titulo": "Altered Carbon", "genero": "Sci-Fi", "score": 9.2},
    {"titulo": "The OA", "genero": "Sci-Fi", "score": 8.7},
    {"titulo": "3%", "genero": "Sci-Fi", "score": 8.5},
    {"titulo": "Sense8", "genero": "Sci-Fi", "score": 8.9},
    {"titulo": "Love, Death & Robots", "genero": "Sci-Fi", "score": 9.0},
]


@given('um usuário com histórico de visualização de "{titulos}"')
def step_usuario_com_historico(context, titulos):
    context.historico = [t.strip() for t in titulos.split(",")]
    context.usuario_novo = False


@given("um usuário novo sem histórico de visualização")
def step_usuario_novo(context):
    context.historico = []
    context.usuario_novo = True


@given("o serviço de recomendação está disponível")
def step_servico_disponivel(context):
    context.servico_recomendacao = MagicMock()
    if getattr(context, "usuario_novo", False):
        context.servico_recomendacao.recomendar.return_value = {
            "tipo": "top_populares",
            "titulos": CATALOGO_TOP_10,
        }
    else:
        context.servico_recomendacao.recomendar.return_value = {
            "tipo": "personalizado",
            "titulos": RECOMENDACOES_SCIFI,
        }


@given("o serviço de recomendação está offline")
def step_servico_offline(context):
    context.servico_recomendacao = MagicMock()
    context.servico_recomendacao.recomendar.side_effect = ServiceUnavailableError(
        "recomendação indisponível"
    )


@when("solicito recomendações personalizadas")
def step_solicitar_recomendacoes(context):
    try:
        context.resultado = context.servico_recomendacao.recomendar(
            historico=context.historico
        )
    except ServiceUnavailableError as e:
        context.erro = e


@then("recebo uma lista com pelo menos {n:d} títulos")
def step_lista_minima(context, n):
    assert context.resultado is not None, "Resultado não deveria ser None"
    assert len(context.resultado["titulos"]) >= n, (
        f"Esperava >= {n} títulos, recebeu {len(context.resultado['titulos'])}"
    )


@then('cada título contém "{campo1}", "{campo2}" e "{campo3}"')
def step_campos_obrigatorios(context, campo1, campo2, campo3):
    for titulo in context.resultado["titulos"]:
        assert campo1 in titulo, f"Campo '{campo1}' ausente em {titulo}"
        assert campo2 in titulo, f"Campo '{campo2}' ausente em {titulo}"
        assert campo3 in titulo, f"Campo '{campo3}' ausente em {titulo}"


@then('os títulos são relevantes ao gênero "{genero}"')
def step_genero_relevante(context, genero):
    for titulo in context.resultado["titulos"]:
        assert titulo["genero"] == genero, (
            f"Esperava gênero '{genero}', obteve '{titulo['genero']}'"
        )


@then("recebo a lista de top 10 populares como fallback")
def step_top_10_fallback(context):
    assert context.resultado["tipo"] == "top_populares"


@then("a lista contém exatamente {n:d} títulos")
def step_lista_exata(context, n):
    assert len(context.resultado["titulos"]) == n, (
        f"Esperava {n} títulos, recebeu {len(context.resultado['titulos'])}"
    )


@then('recebo um erro do tipo "{tipo_erro}"')
def step_erro_tipo(context, tipo_erro):
    assert context.erro is not None, "Esperava um erro, mas nenhum ocorreu"
    assert type(context.erro).__name__ == tipo_erro, (
        f"Esperava {tipo_erro}, obteve {type(context.erro).__name__}"
    )


@then('a mensagem de erro contém "{mensagem}"')
def step_erro_mensagem(context, mensagem):
    assert mensagem in str(context.erro), (
        f"Mensagem '{mensagem}' não encontrada em '{context.erro}'"
    )
