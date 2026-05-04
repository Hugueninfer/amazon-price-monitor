# Monitor de Preços Amazon com Alertas

Script em Python que monitora URLs de produtos na Amazon (ex.: amazon.com.br), grava o histórico em **SQLite** e envia alertas por **e-mail (Gmail)** e **Telegram** quando o preço fica **igual ou abaixo** do valor alvo — com lógica para **não repetir alertas** enquanto o preço continuar abaixo do alvo (só avisa de novo quando subir acima do alvo e depois descer).

## Requisitos

- Python 3.10+
- Conta Gmail com [senha de app](https://support.google.com/accounts/answer/185833) habilitada
- Bot do Telegram (opcional para alertas no Telegram)

## Instalação

```bash
cd amazon-price-monitor
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Copie as variáveis de ambiente:

```bash
copy .env.example .env
```

Edite `.env` com suas credenciais.

Edite `products.json` com os produtos reais:

```json
[
  {
    "name": "Nome curto do produto",
    "url": "https://www.amazon.com.br/dp/XXXXXXXX",
    "target_price": 199.9
  }
]
```

## Gmail (SMTP)

1. Ative a verificação em duas etapas na conta Google.
2. Gere uma **Senha de app** em Segurança da conta.
3. Use `GMAIL_USER` = seu e-mail e `GMAIL_PASSWORD` = a senha de app (16 caracteres).

## Telegram

1. Fale com [@BotFather](https://t.me/BotFather), crie um bot e copie o token para `TELEGRAM_BOT_TOKEN`.
2. Envie uma mensagem ao seu bot e obtenha o `chat_id`:
   - Abra no navegador: `https://api.telegram.org/bot<SEU_TOKEN>/getUpdates`
   - Procure `"chat":{"id": ...}` e use esse número em `TELEGRAM_CHAT_ID`.

Se não quiser usar Telegram, deixe `TELEGRAM_BOT_TOKEN` e `TELEGRAM_CHAT_ID` vazios; o e-mail continuará funcionando se o Gmail estiver configurado.

## Execução

Na pasta do projeto:

```bash
python main.py
```

Na primeira execução é feita uma verificação imediata; depois o intervalo definido em `CHECK_INTERVAL_HOURS` é respeitado.

## Banco de dados

O arquivo `price_history.sqlite3` é criado automaticamente na pasta do projeto.

## Limitações

- A Amazon pode exibir CAPTCHA ou bloquear requisições automatizadas. O script usa `User-Agent` aleatório e atrasos entre requisições, mas **não há garantia** de funcionamento contínuo.
- Preços e HTML da página podem mudar; se o preço não for encontrado, verifique se a URL é de uma página de produto válida.
- Uso responsável: não reduza demais o intervalo entre verificações.

## Licença

Uso educacional / portfólio.
