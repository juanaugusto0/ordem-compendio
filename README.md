# Compendio da Mesa

Documentacao em Markdown publicada como um site estatico pelo GitHub Pages.
O Zensical gera o site a partir dos arquivos em `docs/`; o diretorio `site/`
e gerado durante o build e nao deve ser editado manualmente.

## Adicionar conteudo

Crie um arquivo `.md` na pasta do assunto dentro de `docs/`, por exemplo:

```text
docs/itens/nome-do-item.md
docs/rituais/nome-do-ritual.md
docs/regras/nome-da-regra.md
```

O Zensical inclui automaticamente novas paginas na navegacao, em ordem
alfabetica. Os arquivos `index.md` de cada pasta servem como pagina inicial
daquela secao.

A secao de itens esta separada por tipo de item (`armas`, `protecoes`,
`equipamento-geral`, `itens-paranormais`, `itens-amaldicoados`).
O padrao de ficha de cada tipo esta em `docs/referencias/modelos.md`, e o
registro de mudancas do compendio em `docs/modificacoes.md`.
Nao ha uma secao geral de homebrew: quando houver uma versao homebrew, ela
fica na pagina do assunto correspondente.

Tudo dentro de `docs/` sera publicado e ficara acessivel a qualquer pessoa.
Nao coloque ali material privado, PDFs de livros ou textos protegidos que nao
tenham permissao para publicacao.

## Pre-visualizar no computador

Requer Python 3.11 ou mais recente:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
zensical serve
```

Abra o endereco local mostrado no terminal. Para validar o build:

```powershell
zensical build --strict
```

## Publicar

Duas opcoes estao configuradas. A recomendada (site privado) e o Cloudflare
Pages; o GitHub Pages continua funcionando enquanto a migracao nao termina.

### Cloudflare Pages (site privado)

O workflow em `.github/workflows/cloudflare-pages.yml` gera o site e publica no
Cloudflare Pages. Antes do primeiro push e preciso criar o projeto e os secrets:

1. Crie uma conta no Cloudflare e adicione um dominio a ela (o Cloudflare
   Access exige um dominio ativo na conta).
2. Em **My Profile > API Tokens**, crie um token com a permissao
   **Account > Cloudflare Pages > Edit**.
3. Descubra o **Account ID** no painel da conta (barra lateral direita).
4. No GitHub, abra **Settings > Secrets and variables > Actions** e cadastre
   `CLOUDFLARE_API_TOKEN` e `CLOUDFLARE_ACCOUNT_ID`.
5. Rode o workflow **Publish to Cloudflare Pages** uma vez.

Depois disso, proteja o site:

1. No painel do Cloudflare, abra **Zero Trust > Access > Applications** e crie
   uma aplicacao do tipo **Self-hosted** para o dominio do projeto
   (`ordem-compendio.pages.dev` e/ou o dominio proprio).
2. Crie uma policy **Allow** com a lista dos e-mails da mesa. O login e feito
   por PIN enviado ao e-mail, sem senha para memorizar.
3. Em **Session Duration**, use 24 horas para nao pedir PIN toda hora.

A trava de senha do proprio site (`docs/javascripts/acesso.js` e
`docs/stylesheets/acesso.css`) fica desligada enquanto os testes rodam. Para
religar, descomente `extra_css` e `extra_javascript` no `mkdocs.yml`. Ela e a
segunda camada: o Cloudflare Access barra o acesso ao site; a trava consulta a
API da Jambo (placeholder em `apiUrl`) para validar quem comprou o livro.

### GitHub Pages

O workflow em `.github/workflows/pages.yml` publica automaticamente quando ha
push para a branch `main`.

1. Envie este repositorio para o GitHub.
2. No repositorio, abra **Settings > Pages**.
3. Em **Build and deployment**, selecione **GitHub Actions**.
4. Envie as alteracoes para `main`; o endereco do site aparecera na execucao do
   workflow e em **Settings > Pages**.

Site publicado: <https://juanaugusto0.github.io/ordem-compendio/>

Atencao: o GitHub Pages nao tem autenticacao, entao o conteudo fica publico
mesmo com a trava de senha no navegador.

Se o passo `Deploy site` falhar com `Deployment failed, try again later` ou
ficar parado em `syncing_files`, abra **Actions > Publish documentation** e use
**Run workflow** para gerar uma execucao nova. Nao repita apenas o job falho:
isso duplica o artefato `github-pages` e provoca outro erro.


