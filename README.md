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

## Descrições dos itens

As descrições ficam em `descricoes/itens.md`, um bloco por item:

```markdown
## Garra do Harpia

Texto da descrição do item.
```

O script leva cada bloco para o item de mesmo nome em `docs/itens/`, entre a
etiqueta de fonte e a tabela de dados:

```powershell
python ferramentas/importar_descricoes.py --check      # so valida
python ferramentas/importar_descricoes.py              # grava
python ferramentas/importar_descricoes.py --relatorio docs/referencias/cobertura.md
```

## Descrições das trilhas

Mesmo esquema, com `descricoes/trilhas.md` e as páginas de `docs/trilhas/`. O
arquivo já vem com as 15 trilhas e as 60 habilidades como seções prontas; deixe
em branco o que ainda não colou (o script ignora):

```powershell
python ferramentas/importar_descricoes.py --paginas docs/trilhas --arquivo descricoes/trilhas.md --check
python ferramentas/importar_descricoes.py --paginas docs/trilhas --arquivo descricoes/trilhas.md
```

## Descrições das origens

A página de origens é única (`docs/origens.md`), com 26 origens e 26 poderes.
O arquivo `descricoes/origens.md` já traz as 52 seções:

```powershell
python ferramentas/importar_descricoes.py --paginas docs --arquivo descricoes/origens.md --check
python ferramentas/importar_descricoes.py --paginas docs --arquivo descricoes/origens.md
```

Nas trilhas e nas origens, o título do poder é escrito em HTML
(`<h4 id="...">`) de propósito: assim ele aparece na página mas não entra no
índice lateral.

## Regras do importador (vale para qualquer seção)

Ele recusa nome inexistente (mostrando o nome parecido), nome repetido no
arquivo, texto curto demais, titulo markdown no meio do texto, linha comecando
com `|` e titulo HTML no meio do texto. Rodar de novo substitui o que estiver na
pagina, entao o arquivo em `descricoes/` e a fonte da verdade.

Depois de importar, valide com `zensical build --strict` (ou
`.\.venv\Scripts\python.exe -m zensical build --strict`). O relatorio de
cobertura dos itens fica em `docs/referencias/cobertura.md`.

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

O site vai para o Cloudflare Workers, com uma tela de senha na frente de tudo.
O GitHub Pages continua no repositorio, mas a publicacao automatica esta
desligada porque la o conteudo ficaria publico.

### Cloudflare Workers (site com senha)

O workflow em `.github/workflows/cloudflare-worker.yml` gera o site e roda
`wrangler deploy`. O Worker em `worker/index.js` serve os arquivos de `site/` e,
antes disso, confere um cookie de sessao assinado. Quem nao tem o cookie ve so a
tela de senha.

Primeira publicacao, uma vez so:

1. Crie a conta no Cloudflare (o plano gratuito basta).
2. No computador, dentro do repositorio, rode `npx wrangler login` e autorize no
   navegador. Isso guarda a credencial local.
3. Defina a senha da mesa e a chave que assina o cookie de sessao:

   ```powershell
   npx wrangler secret put SENHA
   npx wrangler secret put SEGREDO
   ```

   `SEGREDO` pode ser qualquer texto longo e aleatorio; ele so serve para
   assinar o cookie. Trocar `SEGREDO` derruba todas as sessoes abertas.

4. Publique: `npx wrangler deploy`. O endereco fica em
   `https://ordem-compendio.jg14253.workers.dev`.

Site publicado: <https://ordem-compendio.jg14253.workers.dev> (pede senha; sem o
secret `SENHA` definido, ninguem entra).

Para publicar pelo GitHub (opcional):

1. Crie um token de API em **Manage account > Account API tokens > Create
   token** (atalho: <https://dash.cloudflare.com/?to=/:account/api-tokens>).
   Escolha o template **Edit Cloudflare Workers** e limite o token a esta conta.
   O valor do token so aparece uma vez, na tela de criacao.
2. No GitHub, abra **Settings > Secrets and variables > Actions > Secrets** e
   cadastre `CLOUDFLARE_API_TOKEN` com esse token e `CLOUDFLARE_ACCOUNT_ID` com
   `3eddf88584aa46493def4ed5c066a90e`. Precisa ser **repository secret**: o
   workflow nao declara `environment:`, entao secret de environment nao chega
   nele.
3. Pronto: cada push na `main` publica. O gatilho manual (**Run workflow**)
   continua disponivel.

Sem esses secrets, o workflow falha; nesse caso publique com `npx wrangler
deploy`.

Se algum dia a conta tiver um dominio no Cloudflare, da para trocar a senha do
Worker pelo **Cloudflare Access** (login por PIN no e-mail, um acesso por
pessoa). O Worker ja resolve o caso sem dominio.

### Validar a senha localmente

```powershell
zensical build --strict
npx wrangler dev --local
```

O `wrangler dev` le a senha provisoria de `.dev.vars` (arquivo local, fora do
Git). Abra o endereco mostrado no terminal: sem a senha correta so aparece a
tela de login.

### GitHub Pages

O workflow em `.github/workflows/pages.yml` continua no repositorio apenas para
execucao manual (**Run workflow**). Nao ha publicacao automatica porque o GitHub
Pages nao tem autenticacao: qualquer pessoa com o link leria o compendio.

Se o passo `Deploy site` falhar com `Deployment failed, try again later` ou
ficar parado em `syncing_files`, use **Run workflow** para gerar uma execucao
nova. Nao repita apenas o job falho: isso duplica o artefato `github-pages` e
provoca outro erro.



