# 📄 Editor de NF-e

Aplicação web para editar o valor total de arquivos XML de Nota Fiscal Eletrônica (NF-e).

## ✨ Funcionalidades

- 📤 Upload de arquivos XML de NF-e
- 📊 Visualização detalhada de todas as informações da nota
- ✏️ Edição do valor total da nota
- ⬇️ Download do arquivo XML modificado
- 🎨 Interface moderna e responsiva

## 🚀 Deploy no Streamlit Cloud

1. Faça fork deste repositório
2. Acesse [share.streamlit.io](https://share.streamlit.io)
3. Faça login com sua conta GitHub
4. Clique em "New app"
5. Selecione este repositório
6. Defina `app.py` como arquivo principal
7. Clique em "Deploy"

## 💻 Executar Localmente

```bash
# Instalar dependências
pip install -r requirements.txt

# Executar aplicação
streamlit run app.py
```

## 📋 Informações Extraídas

A aplicação extrai e exibe:

### Dados da Nota
- Número, Série, Modelo
- Data de emissão
- Natureza da operação
- Quantidade de itens

### Emitente e Destinatário
- Nome completo
- CNPJ/CPF
- Inscrição Estadual
- Município e UF

### Valores
- Valor total da NF-e
- Valor dos produtos
- ICMS, PIS, COFINS
- Frete e Desconto

### Identificação
- Chave de acesso
- Protocolo de autorização

## ⚠️ Aviso Legal

Esta ferramenta é **apenas para fins educacionais e de teste**.

**Importante:** 
- Alterar valores da NF-e invalida a assinatura digital
- Não utilize em ambiente de produção
- Mantenha sempre cópia do arquivo original

## 🛠️ Tecnologias

- Python 3.7+
- Streamlit
- xml.etree.ElementTree (biblioteca nativa)

## 📝 Licença

MIT License - Uso livre para fins educacionais
