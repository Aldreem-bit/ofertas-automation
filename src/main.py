#!/usr/bin/env python3
"""CLI do bot de ofertas (Telegram).

Uso:
  python3 main.py coletar        # coleta via API oficial (exige ML_ACCESS_TOKEN)
  python3 main.py importar       # importa dados/ofertas-manuais.json para a fila
  python3 main.py fila           # lista a fila e os status
  python3 main.py link <id> <link_afiliado>   # anexa link gerado no painel
  python3 main.py postar         # posta a próxima oferta pronta (respeita janela)
  python3 main.py whatsapp       # exporta textos prontos p/ Canal do WhatsApp
  python3 main.py exemplo        # mostra o exemplo de postagem (não posta)
"""
from __future__ import annotations

import sys

from bot_ofertas.coleta_ml import (
    ColetaIndisponivel,
    buscar_ofertas_api,
    carregar_ofertas_manuais,
)
from bot_ofertas.config import Config
from bot_ofertas.fila import Fila
from bot_ofertas.telegram import ErroTelegram, postar_oferta
from bot_ofertas.whatsapp import exportar_para_whatsapp


def main(argv: list[str]) -> int:
    config = Config.from_env()
    fila = Fila(config)
    comando = argv[1] if len(argv) > 1 else "fila"

    if comando == "coletar":
        try:
            ofertas = buscar_ofertas_api(config)
        except ColetaIndisponivel as exc:
            print(f"Coleta indisponível: {exc}")
            return 1
        novas = sum(1 for o in ofertas if fila.adicionar(o))
        print(f"{len(ofertas)} ofertas encontradas, {novas} novas na fila.")
        print("Ofertas sem link de afiliado ficam em 'aguardando_link'.")
        return 0

    if comando == "importar":
        try:
            ofertas = carregar_ofertas_manuais()
        except (ValueError, TypeError) as exc:
            print(f"Arquivo de ofertas inválido: {exc}")
            return 1
        novas = sum(1 for o in ofertas if fila.adicionar(o))
        print(f"{len(ofertas)} ofertas no arquivo, {novas} novas na fila.")
        return 0

    if comando == "fila":
        itens = fila.listar()
        if not itens:
            print("Fila vazia.")
        for oferta_id, status, oferta in itens:
            print(f"#{oferta_id} [{status}] {oferta.titulo} — R$ {oferta.preco:.2f}")
        return 0

    if comando == "link" and len(argv) == 4:
        try:
            fila.anexar_link_afiliado(int(argv[2]), argv[3])
        except ValueError as exc:
            print(f"Não anexou: {exc}")
            return 1
        print(f"Link de afiliado anexado à oferta #{argv[2]}; status: pronta.")
        return 0

    if comando == "postar":
        proxima = fila.proxima_para_postar()
        if not proxima:
            print("Nada para postar agora (janela, espaçamento, limite do dia "
                  "ou nenhuma oferta pronta).")
            return 0
        oferta_id, oferta = proxima
        try:
            postar_oferta(config, oferta)
        except ErroTelegram as exc:
            print(f"Não postou: {exc}")
            return 1
        fila.marcar_postada(oferta_id)
        print(f"Oferta #{oferta_id} postada no canal.")
        return 0

    if comando == "whatsapp":
        prontas = [(i, o) for i, s, o in fila.listar(status="pronta")]
        if not prontas:
            print("Nenhuma oferta pronta para exportar (fila vazia ou "
                  "aguardando link de afiliado).")
            return 0
        print(exportar_para_whatsapp(prontas))
        print("\n# Cole cada bloco no Canal do WhatsApp. Nada foi enviado.")
        return 0

    if comando == "exemplo":
        ofertas = carregar_ofertas_manuais("exemplos/oferta-exemplo.json")
        for oferta in ofertas:
            print(oferta.formatar_postagem())
            print("\n---\n")
        return 0

    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
