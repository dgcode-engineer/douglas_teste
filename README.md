# API de Carrinho com Cupons

API REST em FastAPI que calcula subtotal, desconto e total de um carrinho. Os preços são recebidos como texto em formato brasileiro e todas as respostas monetárias são expressas em centavos inteiros. Os cupons e suas regras ficam em memória; não é necessário configurar banco de dados ou serviços auxiliares.

## Estrutura do projeto

```text
.
├── main.py          # Aplicação FastAPI, validação, preços e regras de cupons
├── test_main.py     # Testes automatizados da API e das regras de negócio
├── requirements.txt # Dependências com versões fixadas
├── README.md        # Documentação do projeto
└── AGENTS.md        # Instruções técnicas do repositório
```

## Requisitos e execução

Requer Python 3.11 ou superior. No Linux ou macOS, crie um ambiente virtual e instale as dependências:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Inicie a API localmente:

```bash
uvicorn main:app --reload
```

### Usando `uv`

Com o `uv` instalado, crie e ative o ambiente virtual e instale as dependências:

```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

Inicie a API e execute os testes com `uv`:

```bash
uv run uvicorn main:app --reload
uv run pytest
```

A API fica disponível em `http://127.0.0.1:8000`; a documentação interativa do FastAPI está em `http://127.0.0.1:8000/docs`. O nível de log pode ser ajustado pela variável `LOG_LEVEL` (padrão: `INFO`).

## Endpoint

`POST /cart/total` recebe uma lista não vazia de itens (`sku`, `unit_price`, `quantity`) e um cupom opcional. Preços aceitam, por exemplo, `"R$ 1.299,00"`, `"34,90"` e `"8,9"`. O desconto percentual é arredondado para baixo; frações de preço menores que um centavo são truncadas.

Exemplo de corpo:

```json
{
  "items": [
    { "sku": "CAFE-500G", "unit_price": "R$ 34,90", "quantity": 3 },
    { "sku": "FILTRO-103", "unit_price": "8,9", "quantity": 2 }
  ],
  "coupon": "DEZ10"
}
```

Resposta de sucesso:

```json
{ "subtotal_cents": 12250, "discount_cents": 1225, "total_cents": 11025 }
```

Cupons disponíveis: `DEZ10` aplica 10% em pedidos a partir de R$ 100,00; `MENOS25` desconta R$ 25,00 a partir de R$ 150,00; `BLACK50` oferece 50%, mas expirou em 30/11/2025. Os códigos diferenciam maiúsculas e minúsculas. A validade inclui o último dia informado e o pedido mínimo é verificado sobre o subtotal antes do desconto. Sem cupom, o desconto é zero. Carrinho ou item inválido retorna `400`, cupom inexistente `404` e cupom expirado ou mínimo não atingido `422`.

## Testes

Execute a suíte automatizada com:

```bash
pytest
```

Os testes cobrem cálculo percentual e fixo, conversão de preços, cupom expirado, mínimo do pedido, entradas inválidas e validade inclusiva.

## Decisões técnicas e uso de IA

O cálculo usa inteiros em centavos para evitar imprecisão de ponto flutuante. Cupons são armazenados em memória, conforme o escopo do desafio. Os logs registram método, rota, status e identificador da requisição, sem registrar o corpo enviado ou segredos.

Usei ChatGPT/Codex para revisar os requisitos e elaborar a implementação e os testes. Aceitei FastAPI, cálculo em centavos e cobertura automatizada; revisei a proposta para não expor variáveis de ambiente nem registrar corpos completos de requisição.
