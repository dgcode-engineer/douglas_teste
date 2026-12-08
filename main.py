import logging
import os
import re
from contextlib import asynccontextmanager
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, localcontext
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field


logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("cart_api")

@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("API de carrinho iniciada")
    yield


app = FastAPI(title="API de Carrinho com Cupons", version="1.0.0", lifespan=lifespan)


class CartItem(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    sku: str = Field(min_length=1, max_length=100)
    unit_price: str = Field(min_length=1, max_length=64)
    quantity: int


class CartRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    items: list[CartItem]
    coupon: str | None = None


@dataclass(frozen=True)
class Coupon:
    kind: Literal["percentage", "fixed"]
    value: int
    minimum_cents: int
    expires_on: date


COUPONS: dict[str, Coupon] = {
    "DEZ10": Coupon("percentage", 10, 10_000, date(2030, 12, 31)),
    "MENOS25": Coupon("fixed", 2_500, 15_000, date(2030, 12, 31)),
    "BLACK50": Coupon("percentage", 50, 0, date(2025, 11, 30)),
}

_PRICE_RE = re.compile(r"^-?(?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d+)?$")


class CartError(Exception):
    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = status_code
        self.message = message


def parse_price_cents(price_text: str) -> int:
    """Parse a Brazilian currency string, truncating fractions below one cent."""
    value_text = price_text.strip()
    if value_text.startswith("R$"):
        value_text = value_text[2:].strip()
    if not _PRICE_RE.fullmatch(value_text):
        raise CartError(400, f"Preço inválido: {price_text!r}.")

    normalized = value_text.replace(".", "").replace(",", ".")
    value = Decimal(normalized)
    if value < 0:
        raise CartError(400, "O preço não pode ser negativo.")
    with localcontext() as context:
        context.prec = max(28, len(normalized) + 2)
        return int(value * 100)


def calculate_cart(payload: CartRequest, today: date | None = None) -> dict[str, int]:
    if not payload.items:
        raise CartError(400, "O carrinho deve conter ao menos um item.")

    subtotal_cents = 0
    for item in payload.items:
        if item.quantity <= 0:
            raise CartError(400, f"A quantidade do item {item.sku!r} deve ser maior que zero.")
        subtotal_cents += parse_price_cents(item.unit_price) * item.quantity

    discount_cents = 0
    if payload.coupon is not None:
        coupon = COUPONS.get(payload.coupon)
        if coupon is None:
            raise CartError(404, "Cupom não encontrado.")

        current_date = today or date.today()
        if current_date > coupon.expires_on:
            raise CartError(422, "Cupom expirado.")
        if subtotal_cents < coupon.minimum_cents:
            raise CartError(422, "O valor do pedido não atingiu o mínimo para este cupom.")

        if coupon.kind == "percentage":
            discount_cents = subtotal_cents * coupon.value // 100
        else:
            discount_cents = coupon.value
        discount_cents = min(discount_cents, subtotal_cents)

    return {
        "subtotal_cents": subtotal_cents,
        "discount_cents": discount_cents,
        "total_cents": subtotal_cents - discount_cents,
    }


@app.exception_handler(RequestValidationError)
async def request_validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    del request
    return JSONResponse(
        status_code=400,
        content={
            "detail": "Requisição inválida.",
            "errors": jsonable_encoder(
                [
                    {"loc": error["loc"], "msg": error["msg"], "type": error["type"]}
                    for error in exc.errors()
                ]
            ),
        },
    )


@app.exception_handler(CartError)
async def cart_error_handler(request: Request, exc: CartError) -> JSONResponse:
    del request
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


@app.middleware("http")
async def log_request(request: Request, call_next):
    request_id = str(uuid4())
    try:
        response = await call_next(request)
    except Exception:
        logger.exception("request_id=%s method=%s path=%s", request_id, request.method, request.url.path)
        raise
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "request_id=%s method=%s path=%s status=%s",
        request_id,
        request.method,
        request.url.path,
        response.status_code,
    )
    return response


@app.post("/cart/total")
async def get_cart_total(payload: CartRequest) -> dict[str, int]:
    return calculate_cart(payload)
