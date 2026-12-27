"""Coleta de ofertas no Mercado Livre — somente vias legítimas.

Fonte escolhida: API oficial do Mercado Livre (api.mercadolibre.com),
endpoint de busca do site MLB (Brasil):

    GET https://api.mercadolibre.com/sites/MLB/search?q=<termo>

Limitações honestas (verificadas em dez/2026):
- A API foi feita para vendedores/integradores. Hoje a busca exige token
  OAuth de um aplicativo registrado no DevCenter do Mercado Livre
  (developers.mercadolibre.com); sem token, a resposta tende a ser 401/403.
  Por isso ML_ACCESS_TOKEN é opcional aqui: sem ele, a coleta retorna
  lista vazia com aviso, sem tentar contornar nada.
- A API NÃO fornece cupons. Cupom só aparece na página de ofertas/cupons
  do site e no painel de afiliados; o campo `cupom` da oferta é preenchido
  manualmente ou a partir de uma fonte que o dono do canal aprove.
- A API NÃO gera link de afiliado. O link por produto sai do Gerador de
  Links do painel de Afiliados e Criadores (fluxo logado) — ver README.
- Nada de scraping de HTML, nada de contornar bloqueio/rate limit:
  em 401/403/429, a coleta para e reporta.

Alternativa sem API: entrada manual/assistida de ofertas (arquivo JSON em
dados/ofertas-manuais.json), que é o caminho seguro para começar — o dono do canal
ou o Muse escolhem a oferta, geram o link no painel e enfileiram.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path

import requests

from .config import Config
from .modelos import Oferta

log = logging.getLogger(__name__)

API_BASE = "https://api.mercadolibre.com"
SITE_ID = "MLB"  # Brasil

# Termos de busca do nicho do canal.
TERMOS_HOME_OFFICE = [
    "monitor ips 24",
    "cadeira ergonômica escritório",
    "mesa escritório",
    "suporte monitor articulado",
    "teclado mecânico",
    "mouse sem fio",
    "luminária mesa led",
    "organizador cabos mesa",
    "webcam full hd",
    "hub usb c",
]


class ColetaIndisponivel(Exception):
    """Coleta automática indisponível (sem token, bloqueio, rate limit)."""


def buscar_ofertas_api(config: Config, termos: list[str] | None = None,
                       limite_por_termo: int = 10) -> list[Oferta]:
    """Busca anúncios com desconto via API oficial. Exige ML_ACCESS_TOKEN."""
    if not config.ml_access_token:
        raise ColetaIndisponivel(
            "ML_ACCESS_TOKEN não definido: a busca da API oficial exige token "
            "OAuth de aplicativo registrado no DevCenter. Use a entrada "
            "manual (dados/ofertas-manuais.json) ou registre o aplicativo."
        )
    ofertas: list[Oferta] = []
    headers = {"Authorization": f"Bearer {config.ml_access_token}"}
    for termo in termos or TERMOS_HOME_OFFICE:
        try:
            resp = requests.get(
                f"{API_BASE}/sites/{SITE_ID}/search",
                params={"q": termo, "limit": limite_por_termo, "condition": "new"},
                headers=headers,
                timeout=30,
            )
        except requests.RequestException as exc:
            raise ColetaIndisponivel(f"falha de rede na API: {exc}") from exc
        if resp.status_code in (401, 403, 429):
            raise ColetaIndisponivel(
                f"API respondeu {resp.status_code} para '{termo}'; coleta "
                "interrompida sem tentar contornar."
            )
        resp.raise_for_status()
        for item in resp.json().get("results", []):
            preco = item.get("price")
            original = item.get("original_price")
            if not preco or not item.get("permalink"):
                continue
            ofertas.append(
                Oferta(
                    titulo=item.get("title", "").strip(),
                    preco=float(preco),
                    preco_original=float(original) if original else None,
                    url_produto=item["permalink"],
                    imagem_url=item.get("thumbnail"),
                    fonte="api-oficial-ml",
                )
            )
    return ofertas


def carregar_ofertas_manuais(caminho: str = "dados/ofertas-manuais.json") -> list[Oferta]:
    """Entrada assistida: JSON com ofertas escolhidas e link já gerado.

    Formato de cada item:
    {"titulo": "...", "preco": 449.0, "preco_original": 659.0,
     "cupom": "EXEMPLO10", "url_produto": "https://...",
     "link_afiliado": "https://meli.la/...", "imagem_url": "https://..."}
    """
    arquivo = Path(caminho)
    if not arquivo.is_absolute():
        # Ancorado na raiz do projeto, não no cwd (cron de qualquer pasta).
        arquivo = Path(__file__).resolve().parent.parent / arquivo
    if not arquivo.exists():
        return []
    dados = json.loads(arquivo.read_text(encoding="utf-8"))
    if not isinstance(dados, list):
        raise ValueError(f"{arquivo.name}: esperado uma lista de ofertas")
    campos = set(Oferta.__dataclass_fields__)
    ofertas = []
    for indice, item in enumerate(dados):
        if not isinstance(item, dict):
            raise ValueError(f"{arquivo.name}[{indice}]: esperado um objeto")
        desconhecidos = set(item) - campos
        if desconhecidos:
            raise ValueError(
                f"{arquivo.name}[{indice}]: campos desconhecidos "
                f"{sorted(desconhecidos)}"
            )
        item.setdefault("fonte", "manual")
        ofertas.append(Oferta(**item))
    return ofertas
