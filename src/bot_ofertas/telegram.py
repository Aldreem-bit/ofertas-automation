"""Postagem no canal do Telegram via Bot API oficial (requests)."""
from __future__ import annotations

import requests

from .config import Config
from .modelos import Oferta

API_BASE = "https://api.telegram.org"


class ErroTelegram(Exception):
    pass


def postar_oferta(config: Config, oferta: Oferta) -> dict:
    """Posta foto + legenda (ou só texto, sem foto) no canal configurado."""
    erros = config.validate_for_posting()
    if erros:
        raise ErroTelegram("; ".join(erros))
    texto = oferta.formatar_postagem()
    base = f"{API_BASE}/bot{config.telegram_bot_token}"
    try:
        resp = _postar(base, config, oferta, texto)
    except requests.RequestException:
        # Sem detalhe da exceção: a URL contém o token do bot.
        raise ErroTelegram("falha de rede ao falar com o Telegram") from None
    try:
        dados = resp.json()
    except ValueError:
        raise ErroTelegram(
            f"Telegram respondeu {resp.status_code} sem JSON válido"
        ) from None
    if not dados.get("ok"):
        raise ErroTelegram(f"Telegram recusou a postagem: {dados}")
    return dados["result"]


def _postar(base, config, oferta, texto):
    if oferta.imagem_url:
        return requests.post(
            f"{base}/sendPhoto",
            json={
                "chat_id": config.telegram_channel_id,
                "photo": oferta.imagem_url,
                "caption": texto,
                "parse_mode": "Markdown",
            },
            timeout=30,
        )
    return requests.post(
        f"{base}/sendMessage",
        json={
            "chat_id": config.telegram_channel_id,
            "text": texto,
            "parse_mode": "Markdown",
            "disable_web_page_preview": False,
        },
        timeout=30,
    )
