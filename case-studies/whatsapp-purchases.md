<img src="../assets/gifted.png" width="560" alt="Exemplo do Gifted: a frase “Comprei um pacote de folha A4 por 30 reais” vira uma linha de planilha com produto, preço e data." />

# Gifted: registro de compras pelo WhatsApp

**Português** · [English](#english) · [Voltar ao perfil](../README.md)

O Gifted registra compras numa planilha do Google Sheets a partir de uma mensagem ou de um áudio no WhatsApp. É um protótipo, e uma artesã autônoma já usou.

## O problema

Anotar compra em planilha pede produto, preço e data, uma coluna de cada vez.

## Como funciona

A pessoa manda uma frase comum, escrita ou falada, como “Comprei um pacote de folha A4 por 30 reais”. O exemplo é inventado.

```mermaid
flowchart TD
    A[Mensagem ou áudio no WhatsApp] --> B{Tipo de entrada}
    B -->|Áudio| C[Transcrição com OpenAI]
    B -->|Texto| D[Extração dos dados da compra]
    C --> D
    D --> E[Script organiza os campos]
    E --> F[Registro no Google Sheets]
    F --> G[Identificador por compra]
```

Cada compra recebe um identificador, usado para encontrar ou apagar um registro. Quem registra só pode registrar. Quem administra também pode excluir compras e limpar o histórico.

Feito com Python, JavaScript, OpenAI e a API do Google Sheets.

## O que ainda não existe

- O código não é público.
- Não medi quanto tempo o Gifted economiza nem quantos erros evita.

Para ver um projeto com código aberto e demonstração, abre o [chatbot da Prime Prep](https://github.com/4Kwko/primeprep-chatbot).

## English

Gifted logs purchases in a Google Sheets spreadsheet from a WhatsApp message or voice note. It is a prototype, and a freelance craftswoman has used it.

You send an ordinary sentence, typed or spoken, such as “I bought a pack of A4 paper for 30 reais”. OpenAI transcribes the voice notes, a script extracts product, price and date, and the purchase goes to the spreadsheet with its own ID. Regular users can only add purchases. Admins can also delete them and clear the history.

Built with Python, JavaScript, OpenAI and the Google Sheets API. The code is not public, and I have not measured how much time it saves.
