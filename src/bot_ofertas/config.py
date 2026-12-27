"""Configuração por variáveis de ambiente. Nenhum segredo fica no código."""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    telegram_bot_token: str = ""
    telegram_channel_id: str = ""  # ex.: @HomeOfficeEmOferta ou -1001234567890
    ml_access_token: str = ""  # token OAuth do app de desenvolvedor (opcional)
    affiliate_profile_url: str = "https://www.mercadolivre.com.br/social/SEU_PERFIL"
    timezone: str = "America/Recife"
    # Janela de postagem (horário comercial) e espaçamento mínimo entre posts.
    post_start_hour: int = 8
    post_end_hour: int = 21
    min_interval_minutes: int = 90
    max_posts_per_day: int = 8
    # Só entra oferta com desconto real mínimo (sobre o preço original do anúncio)
    # ou com cupom informado.
    min_discount_percent: float = 15.0
    db_path: str = "dados/ofertas.db"

    @classmethod
    def from_env(cls) -> "Config":
        return cls(
            telegram_bot_token=os.environ.get("TELEGRAM_BOT_TOKEN", ""),
            telegram_channel_id=os.environ.get("TELEGRAM_CHANNEL_ID", ""),
            ml_access_token=os.environ.get("ML_ACCESS_TOKEN", ""),
            affiliate_profile_url=os.environ.get(
                "ML_AFFILIATE_PROFILE_URL",
                "https://www.mercadolivre.com.br/social/SEU_PERFIL",
            ),
            timezone=os.environ.get("BOT_TIMEZONE", "America/Recife"),
            post_start_hour=int(os.environ.get("POST_START_HOUR", "8")),
            post_end_hour=int(os.environ.get("POST_END_HOUR", "21")),
            min_interval_minutes=int(os.environ.get("MIN_INTERVAL_MINUTES", "90")),
            max_posts_per_day=int(os.environ.get("MAX_POSTS_PER_DAY", "8")),
            min_discount_percent=float(os.environ.get("MIN_DISCOUNT_PERCENT", "15")),
            db_path=os.environ.get("BOT_DB_PATH", "dados/ofertas.db"),
        )

    def validate_for_posting(self) -> list[str]:
        """Erros que impedem postar (não impedem coletar/formatar)."""
        errors = []
        if not self.telegram_bot_token:
            errors.append("TELEGRAM_BOT_TOKEN não definido")
        if not self.telegram_channel_id:
            errors.append("TELEGRAM_CHANNEL_ID não definido")
        return errors
