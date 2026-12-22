from pydantic import BaseModel, ConfigDict
from typing import Optional


class SistemaConfigBase(BaseModel):
    openrouter_key: Optional[str] = None
    openrouter_model: Optional[str] = None
    uazapi_base_url: Optional[str] = None
    uazapi_admin_token: Optional[str] = None
    stripe_publishable_key: Optional[str] = None
    stripe_secret_key: Optional[str] = None
    stripe_webhook_secret: Optional[str] = None


class SistemaConfigUpdate(BaseModel):
    openrouter_key: Optional[str] = None
    openrouter_model: Optional[str] = None
    uazapi_base_url: Optional[str] = None
    uazapi_admin_token: Optional[str] = None
    stripe_publishable_key: Optional[str] = None
    stripe_secret_key: Optional[str] = None
    stripe_webhook_secret: Optional[str] = None


class SistemaConfigResponse(BaseModel):
    has_openrouter_key: bool
    openrouter_model: str
    uazapi_base_url: Optional[str] = None
    has_uazapi_admin_token: bool = False
    stripe_publishable_key: Optional[str] = None
    has_stripe_secret_key: bool = False
    has_stripe_webhook_secret: bool = False
    webhook_url: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
