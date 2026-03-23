from behave import given, when, then
from unittest.mock import MagicMock


class DatabaseUnavailableError(Exception):
    pass


@given('um usuário "{user_id}" autenticado')
def step_usuario_autenticado(context, user_id):
    context.user_id = user_id
    context.historico_db = {}


@given("o serviço de histórico está disponível")
def step_historico_disponivel(context):
    context.servico_historico = MagicMock()

    registros = getattr(context, "historico_db", {})

    def registrar(user_id, video_id, minutos):
        registros[video_id] = {"video_id": video_id, "minutos": minutos}
        return {"status": "ok"}

    def consultar(user_id):
        return {"registros": list(registros.values())}

    context.servico_historico.registrar.side_effect = registrar
    context.servico_historico.consultar.side_effect = consultar


@given('já existe um registro do vídeo "{video_id}" com {minutos:d} minutos')
def step_registro_existente(context, video_id, minutos):
    context.historico_db[video_id] = {"video_id": video_id, "minutos": minutos}


@given("o banco de dados do histórico está indisponível")
def step_banco_indisponivel(context):
    context.servico_historico = MagicMock()
    context.servico_historico.registrar.side_effect = DatabaseUnavailableError(
        "banco de dados indisponível"
    )
    context.servico_historico.consultar.side_effect = DatabaseUnavailableError(
        "banco de dados indisponível"
    )


@when('registro a visualização do vídeo "{video_id}" com {minutos:d} minutos assistidos')
def step_registrar_visualizacao(context, video_id, minutos):
    try:
        context.servico_historico.registrar(
            user_id=context.user_id, video_id=video_id, minutos=minutos
        )
    except DatabaseUnavailableError as e:
        context.erro = e


@when("consulto o histórico do usuário")
def step_consultar_historico(context):
    try:
        context.resultado = context.servico_historico.consultar(
            user_id=context.user_id
        )
    except DatabaseUnavailableError as e:
        context.erro = e


@then('o histórico contém o vídeo "{video_id}"')
def step_historico_contem_video(context, video_id):
    assert context.resultado is not None
    videos = [r["video_id"] for r in context.resultado["registros"]]
    assert video_id in videos, f"Vídeo '{video_id}' não encontrado no histórico: {videos}"


@then("o registro mostra {minutos:d} minutos assistidos")
def step_minutos_assistidos(context, minutos):
    registro = context.resultado["registros"][-1]
    assert registro["minutos"] == minutos, (
        f"Esperava {minutos} min, obteve {registro['minutos']} min"
    )


@then('o histórico contém apenas {n:d} registro do vídeo "{video_id}"')
def step_registro_unico(context, n, video_id):
    registros = [r for r in context.resultado["registros"] if r["video_id"] == video_id]
    assert len(registros) == n, (
        f"Esperava {n} registro(s) de '{video_id}', encontrou {len(registros)}"
    )
