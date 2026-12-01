import argparse
import os
import re
from datetime import datetime
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
ORDER_FOLDER = "pedidos"
OUTPUT_FILENAME_TEMPLATE = "pedido_{timestamp}.txt"
TEST_MODE = False

ESC = '\x1b'  # ESC/POS command prefix

WELCOME_MESSAGE = (
    "Olá! Sou o bot de pedidos.\n"
    "Envie seu pedido em texto e eu vou imprimir automaticamente na impressora térmica."
)

HELP_MESSAGE = (
    "Use este bot assim:\n"
    "1. Abra o Telegram e envie o pedido como mensagem de texto.\n"
    "2. Se quiser, comece a mensagem com 'Cliente: Nome' ou 'Nome: Nome' para indicar o cliente real.\n"
    "3. O programa no PC recebe a mensagem, salva em um arquivo e manda imprimir.\n"
    "4. Mantenha o computador ligado e o bot em execução."
)


def parse_full_message(mensagem: str) -> tuple[str, str, str]:
    client = ""
    obs = ""
    
    # Extract client if starts with "cliente [name] quer"
    if mensagem.lower().startswith("cliente "):
        parts = mensagem.split(" quer ", 1)
        if len(parts) == 2:
            client_part = parts[0][8:].strip()  # After "cliente "
            client = client_part
            mensagem = parts[1]
    
    # Extract obs from (obs ...)
    obs_match = re.search(r'\(obs (.+?)\)', mensagem, re.IGNORECASE)
    if obs_match:
        obs = obs_match.group(1).strip()
        mensagem = re.sub(r'\(obs .+?\)', '', mensagem, flags=re.IGNORECASE).strip()
    
    return client, mensagem, obs


def parse_order_message(mensagem: str) -> str:
    # Split by commas and format as list
    items = [item.strip().capitalize() for item in mensagem.split(',') if item.strip()]
    if items:
        return "\n".join(f"- {item}" for item in items)
    return mensagem


def format_order_text(usuario: str, horario: str, mensagem: str, obs: str) -> str:
    parsed_mensagem = parse_order_message(mensagem)
    is_obs = bool(obs)
    bold_start = ESC + 'E\x01' if is_obs else ''
    bold_end = ESC + 'E\x00' if is_obs else ''
    large_start = ESC + '!\x10'  # Double height and width for larger font
    large_end = ESC + '!\x00'    # Reset to normal

    obs_line = f"Obs: {obs}\n" if obs else ""

    return (
        large_start +
        "==============================\n"
        "       NOVO PEDIDO RECEBIDO\n"
        "==============================\n"
        f"Data/hora: {horario}\n"
        f"Cliente: {usuario}\n"
        "------------------------------\n" +
        f"{parsed_mensagem}\n" +
        "------------------------------\n" +
        bold_start + obs_line + bold_end +
        "Obrigado!\n"
        "==============================\n" +
        large_end
    )


def extract_client_name_and_message(mensagem: str) -> tuple[str, str]:
    lines = mensagem.splitlines()
    if lines:
        first_line = lines[0].strip()
        if ":" in first_line:
            key, value = first_line.split(":", 1)
            if key.strip().lower() in {"cliente", "nome", "nome do cliente"} and value.strip():
                return value.strip(), "\n".join(lines[1:]).strip()
    return "", mensagem


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(WELCOME_MESSAGE)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(HELP_MESSAGE)


async def receber(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        await update.message.reply_text(
            "Por favor, envie apenas texto. Eu consigo imprimir pedidos escritos no Telegram."
        )
        return

    mensagem = update.message.text.strip()
    cliente_especificado, mensagem_corpo, obs = parse_full_message(mensagem)
    usuario = cliente_especificado or update.effective_user.full_name or "Cliente"
    horario = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    texto_formatado = format_order_text(usuario, horario, mensagem_corpo, obs)

    os.makedirs(ORDER_FOLDER, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = os.path.join(ORDER_FOLDER, OUTPUT_FILENAME_TEMPLATE.format(timestamp=timestamp))

    with open(output_file, "w", encoding="utf-8") as arquivo:
        arquivo.write(texto_formatado)

    try:
        if TEST_MODE:
            await update.message.reply_text(
                f"Pedido salvo em modo de teste ✅\nArquivo: {output_file}"
            )
            print(f"[{horario}] Pedido salvo (modo teste): {output_file}")
        else:
            os.startfile(output_file, "print")
            await update.message.reply_text("Pedido recebido e enviado para impressão ✅")
            print(f"[{horario}] Pedido impresso: {usuario} - {mensagem}")
    except OSError as erro:
        await update.message.reply_text(
            "Erro ao imprimir. Verifique se a impressora térmica está instalada e funcionando no Windows."
        )
        print("Erro ao enviar para a impressora:", erro)


async def unknown_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "Desculpe, eu só posso imprimir mensagens de texto."
        )


def main() -> None:
    global TEST_MODE

    parser = argparse.ArgumentParser(description="Bot Telegram para imprimir pedidos no Windows")
    parser.add_argument(
        "--test",
        action="store_true",
        help="Salvar o pedido em arquivo sem enviar para a impressora",
    )
    args = parser.parse_args()

    TEST_MODE = args.test
    token = TOKEN.strip()
    if not token:
        print("ERRO: defina a variável de ambiente TELEGRAM_BOT_TOKEN com o token do BotFather")
        return

    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, receber))
    app.add_handler(MessageHandler(filters.ALL, unknown_message))

    if TEST_MODE:
        print("BOT FUNCIONANDO EM MODO DE TESTE. Os pedidos serão salvos em arquivo, mas não serão impressos.")
    else:
        print("BOT FUNCIONANDO... Aguarde mensagens no Telegram.")
    app.run_polling()


if __name__ == "__main__":
    main()
