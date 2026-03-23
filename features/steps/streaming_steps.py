from behave import given, when, then
from unittest.mock import MagicMock


class VideoNotFoundError(Exception):
    pass


PERFIS_QUALIDADE = {
    "1080p": {"qualidade": "1080p", "bitrate_kbps": 8000, "banda_minima_mbps": 10},
    "720p": {"qualidade": "720p", "bitrate_kbps": 5000, "banda_minima_mbps": 5},
    "480p": {"qualidade": "480p", "bitrate_kbps": 1500, "banda_minima_mbps": 2},
}


def selecionar_qualidade(banda_mbps):
    if banda_mbps >= 10:
        return PERFIS_QUALIDADE["1080p"]
    elif banda_mbps >= 5:
        return PERFIS_QUALIDADE["720p"]
    else:
        return PERFIS_QUALIDADE["480p"]


@given('um vídeo "{video_id}" disponível no catálogo')
def step_video_disponivel(context, video_id):
    context.video_id = video_id
    context.video_existe = True


@given('um vídeo "{video_id}" que não existe no catálogo')
def step_video_inexistente(context, video_id):
    context.video_id = video_id
    context.video_existe = False


@given("a banda do usuário é de {banda:d} Mbps")
def step_banda_usuario(context, banda):
    context.banda_mbps = banda


@given("o serviço de streaming está disponível")
def step_streaming_disponivel(context):
    context.servico_streaming = MagicMock()

    if not getattr(context, "video_existe", True):
        context.servico_streaming.iniciar_stream.side_effect = VideoNotFoundError(
            "vídeo não encontrado"
        )
    else:
        banda = getattr(context, "banda_mbps", 25)
        perfil = selecionar_qualidade(banda)
        context.servico_streaming.iniciar_stream.return_value = {
            "status": "playing",
            "video_id": getattr(context, "video_id", "V-00000"),
            "qualidade": perfil["qualidade"],
            "bitrate_kbps": perfil["bitrate_kbps"],
        }


@when("inicio a reprodução do vídeo")
def step_iniciar_reproducao(context):
    try:
        context.resultado = context.servico_streaming.iniciar_stream(
            video_id=context.video_id,
            banda_mbps=getattr(context, "banda_mbps", None),
        )
    except VideoNotFoundError as e:
        context.erro = e


@then("o stream é iniciado com sucesso")
def step_stream_sucesso(context):
    assert context.resultado is not None, "Resultado não deveria ser None"
    assert context.resultado["status"] == "playing"


@then('a qualidade selecionada é "{qualidade}"')
def step_qualidade(context, qualidade):
    assert context.resultado["qualidade"] == qualidade, (
        f"Esperava '{qualidade}', obteve '{context.resultado['qualidade']}'"
    )


@then("o bitrate é de {bitrate:d} kbps")
def step_bitrate(context, bitrate):
    assert context.resultado["bitrate_kbps"] == bitrate, (
        f"Esperava {bitrate} kbps, obteve {context.resultado['bitrate_kbps']} kbps"
    )
