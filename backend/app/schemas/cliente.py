import re
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, field_validator


_OPTIONAL_STR_FIELDS = (
    "nome_fantasia",
    "cnpj",
    "cpf",
    "email",
    "telefone",
    "contato_nome",
    "contato_cargo",
    "endereco",
    "numero",
    "complemento",
    "bairro",
    "cidade",
    "estado",
    "cep",
    "observacoes",
)


class _ClienteNormalizeMixin:
    """Normaliza campos opcionais, documentos (CPF/CNPJ) e endereço (CEP/UF) de clientes."""

    @field_validator(*_OPTIONAL_STR_FIELDS, mode="before", check_fields=False)
    @classmethod
    def _empty_to_none(cls, v):
        if isinstance(v, str) and not v.strip():
            return None
        return v

    @field_validator("cpf", mode="before", check_fields=False)
    @classmethod
    def _normalizar_cpf(cls, v: Optional[str]) -> Optional[str]:
        if not v or not isinstance(v, str):
            return v
        digits = re.sub(r"\D", "", v)
        if len(digits) == 11:
            return f"{digits[:3]}.{digits[3:6]}.{digits[6:9]}-{digits[9:]}"
        return v.strip()[:14]

    @field_validator("cnpj", mode="before", check_fields=False)
    @classmethod
    def _normalizar_cnpj(cls, v: Optional[str]) -> Optional[str]:
        if not v or not isinstance(v, str):
            return v
        digits = re.sub(r"\D", "", v)
        if len(digits) == 14:
            return f"{digits[:2]}.{digits[2:5]}.{digits[5:8]}/{digits[8:12]}-{digits[12:]}"
        return v.strip()[:18]

    @field_validator("cep", mode="before", check_fields=False)
    @classmethod
    def _normalizar_cep(cls, v: Optional[str]) -> Optional[str]:
        if not v or not isinstance(v, str):
            return v
        digits = re.sub(r"\D", "", v)
        if len(digits) == 8:
            return f"{digits[:5]}-{digits[5:]}"
        return v.strip()[:10]

    @field_validator("estado", mode="before", check_fields=False)
    @classmethod
    def _normalizar_estado(cls, v: Optional[str]) -> Optional[str]:
        if not v or not isinstance(v, str):
            return v
        return v.strip().upper()[:2]


class ClienteBase(_ClienteNormalizeMixin, BaseModel):
    razao_social: str
    nome_fantasia: Optional[str] = None
    cnpj: Optional[str] = None
    cpf: Optional[str] = None
    email: Optional[EmailStr] = None
    telefone: Optional[str] = None
    contato_nome: Optional[str] = None
    contato_cargo: Optional[str] = None
    endereco: Optional[str] = None
    numero: Optional[str] = None
    complemento: Optional[str] = None
    bairro: Optional[str] = None
    cidade: Optional[str] = None
    estado: Optional[str] = None
    cep: Optional[str] = None
    observacoes: Optional[str] = None


class ClienteCreate(ClienteBase):
    pass


class ClienteUpdate(_ClienteNormalizeMixin, BaseModel):
    razao_social: Optional[str] = None
    nome_fantasia: Optional[str] = None
    cnpj: Optional[str] = None
    cpf: Optional[str] = None
    email: Optional[EmailStr] = None
    telefone: Optional[str] = None
    contato_nome: Optional[str] = None
    contato_cargo: Optional[str] = None
    endereco: Optional[str] = None
    numero: Optional[str] = None
    complemento: Optional[str] = None
    bairro: Optional[str] = None
    cidade: Optional[str] = None
    estado: Optional[str] = None
    cep: Optional[str] = None
    observacoes: Optional[str] = None


class ClienteResponse(ClienteBase):
    id: str
    empresa_id: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ClienteListResponse(BaseModel):
    items: list[ClienteResponse]
    total: int
    skip: int
    limit: int
