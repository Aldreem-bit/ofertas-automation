"""Versão WhatsApp do bot de ofertas — caminho legítimo, sem automação não oficial.

Avaliação honesta dos caminhos (dez/2026):
1. Canal do WhatsApp (recomendado para começar): o dono cria o canal
   o canal no app e posta as ofertas. Não existe API
   pública oficial para postar em Canal; bibliotecas não oficiais
   (whatsapp-web.js, Baileys etc.) violam os termos e arriscam banimento
   do número. Por isso este módulo NÃO envia nada sozinho: ele gera o
   texto pronto (com foto indicada) para postagem manual ou assistida
   pelo WhatsApp Web logado dele, com ele aprovando cada postagem.
2. Grupo + lista de transmissão: grupo serve para conversa, mas link de
   afiliado em grupo privado pode violar os termos do programa do
   Mercado Livre; lista de transmissão só alcança quem salvou o número e
   vira spam fácil. Não recomendado como canal principal de ofertas.
3. WhatsApp Business API oficial (Meta): legítima, mas é para atendimento
   comercial com mensagens-modelo aprovadas, custo por conversa e
   verificação de empresa; não é feita para canal de ofertas/afiliados e
   não posta em Canal. Inviável para começar.

Conclusão: mesma fila do Telegram; cada oferta pronta gera duas versões do
texto — Telegram (postagem automática via Bot API oficial) e WhatsApp
(texto pronto para ele colar/postar no Canal, ou postagem assistida com
aprovação dele no WhatsApp Web). Nada de envio em massa.
"""
from __future__ import annotations

from .modelos import Oferta, formatar_brl


def formatar_postagem_whatsapp(oferta: Oferta) -> str:
    """Texto no formato do WhatsApp (*negrito*, _itálico_, sem Markdown)."""
    linhas = [f"🖥️ *{oferta.titulo.strip()}*", ""]
    desconto = oferta.desconto_percent
    if oferta.preco_original and desconto:
        linhas.append(
            f"De {formatar_brl(oferta.preco_original)} por "
            f"*{formatar_brl(oferta.preco)}* (-{desconto:.0f}%)"
        )
    else:
        linhas.append(f"Por *{formatar_brl(oferta.preco)}*")
    if oferta.cupom:
        linhas.append(f"🎟️ Cupom: *{oferta.cupom}*")
    linhas.append("")
    linhas.append(f"👉 {oferta.link_para_postar}")
    linhas.append("")
    linhas.append("_Preço e cupom podem mudar na loja. Link de afiliado._")
    return "\n".join(linhas)


def exportar_para_whatsapp(ofertas: list[tuple[int, Oferta]]) -> str:
    """Bloco de textos prontos para colar no Canal do WhatsApp, um por oferta."""
    partes = []
    for oferta_id, oferta in ofertas:
        cabecalho = f"### Oferta #{oferta_id}"
        if oferta.imagem_url:
            cabecalho += f"\nFoto: {oferta.imagem_url}"
        partes.append(cabecalho + "\n\n" + formatar_postagem_whatsapp(oferta))
    return "\n\n---\n\n".join(partes)
