# Sistema de Impressão Automática via Telegram + Impressora Térmica

Uma solução simples para receber pedidos pelo Telegram e imprimir automaticamente em uma impressora térmica no Windows.

## O que faz
Envie uma mensagem para o seu bot do Telegram e o computador recebe automaticamente e imprime na impressora térmica.

## O que você precisa
- Telegram no celular
- Windows no computador
- Internet no computador
- Impressora térmica instalada e imprimindo normalmente
- Python instalado
- Token do bot criado pelo BotFather

## Passos rápidos

1. Crie o bot no Telegram usando o BotFather.
2. Copie o token do bot.
3. Instale Python e marque "Add Python to PATH".
4. Instale a biblioteca no Windows:
   ```bash
   pip install python-telegram-bot
   ```
5. Defina a variável de ambiente `TELEGRAM_BOT_TOKEN` com o token do bot.

   No PowerShell temporariamente:
   ```powershell
   $env:TELEGRAM_BOT_TOKEN = "SEU_TOKEN_AQUI"
   ```

   Para tornar permanente:
   ```powershell
   setx TELEGRAM_BOT_TOKEN "SEU_TOKEN_AQUI"
   ```

6. Libere quem pode imprimir (obrigatório). Rode o bot uma vez, mande `/meuid` para ele no Telegram e copie o número. Depois defina a variável `TELEGRAM_ALLOWED_IDS` com um ou mais IDs separados por vírgula:

   ```powershell
   setx TELEGRAM_ALLOWED_IDS "123456789"
   ```

   Sem essa lista, o bot não imprime nada. Mensagens de contas fora da lista são recusadas e só o ID de quem tentou aparece no log.

7. Execute:
   ```powershell
   python impressora.py
   ```

### Testes automáticos
```powershell
python -m unittest -v
```

### Teste sem impressora
Você pode testar mesmo sem impressora usando o modo de teste:
```powershell
python impressora.py --test
```
O bot irá receber a mensagem, criar o arquivo em `pedidos/` e não tentará imprimir.

8. Envie uma mensagem para o bot no Telegram.

## Como usar
- Abra o bot no Telegram
- Envie um pedido como texto
- O computador cria o arquivo `pedido.txt` e manda imprimir automaticamente

## Importante
- O computador precisa ficar ligado
- O programa precisa estar em execução
- A impressora térmica precisa estar instalada e funcionando no Windows

## Como rodar no Agendador de Tarefas do Windows
1. Abra o Agendador de Tarefas.
2. Crie uma nova tarefa básica.
3. Escolha "Ao iniciar o computador" ou "Ao fazer logon".
4. No passo de ação, escolha "Iniciar um programa".
5. Use o caminho do Python e o script:
   - Programa/script: `C:\caminho\para\venv\Scripts\python.exe`
   - Adicionar argumentos: `impressora.py`
   - Iniciar em: `C:\caminho\para\seu\projeto`
6. Marque a tarefa para rodar com maior privilégio, se necessário.

> O token deve estar definido como variável de ambiente do usuário ou do sistema antes de iniciar a tarefa.
