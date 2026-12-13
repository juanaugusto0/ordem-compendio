// Portao de acesso do compendio: sem cookie de sessao valido, o visitante so ve
// a tela de senha. A senha e a chave do cookie ficam nos secrets do Worker.

const COOKIE = "sessao";
const DIAS = 7;

async function assinar(texto, segredo) {
  const chave = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(segredo),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"],
  );
  const assinatura = await crypto.subtle.sign("HMAC", chave, new TextEncoder().encode(texto));
  return btoa(String.fromCharCode(...new Uint8Array(assinatura)))
    .replace(/\+/g, "-")
    .replace(/\//g, "_")
    .replace(/=+$/, "");
}

async function criarCookie(segredo) {
  const expira = Date.now() + DIAS * 24 * 60 * 60 * 1000;
  const valor = String(expira);
  return `${valor}.${await assinar(valor, segredo)}`;
}

async function cookieValido(request, segredo) {
  const cabecalho = request.headers.get("Cookie") || "";
  const par = cabecalho
    .split(";")
    .map((p) => p.trim())
    .find((p) => p.startsWith(COOKIE + "="));
  if (!par) return false;
  const valor = par.slice(COOKIE.length + 1);
  const [expira, assinatura] = valor.split(".");
  if (!expira || !assinatura) return false;
  if (Number(expira) < Date.now()) return false;
  return (await assinar(expira, segredo)) === assinatura;
}

function paginaLogin(erro) {
  return `<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Compendio da Mesa</title>
<style>
  :root { color-scheme: dark; }
  body { margin: 0; min-height: 100vh; display: grid; place-items: center;
         background: #121212; color: #e6e6e6; font-family: system-ui, sans-serif; }
  form { background: #1e1e1e; padding: 2rem; border-radius: 12px; width: min(22rem, 90vw);
         box-shadow: 0 8px 30px #0008; display: grid; gap: 1rem; }
  h1 { margin: 0; font-size: 1.25rem; font-weight: 600; }
  p { margin: 0; font-size: .9rem; color: #a5a5a5; }
  input { padding: .7rem .8rem; border-radius: 8px; border: 1px solid #333;
          background: #151515; color: inherit; font-size: 1rem; }
  button { padding: .7rem; border: 0; border-radius: 8px; background: #6d3bd1;
           color: #fff; font-size: 1rem; font-weight: 600; cursor: pointer; }
  button:hover { background: #7f4ce0; }
  .erro { color: #ff8a8a; font-size: .85rem; }
</style>
</head>
<body>
<form method="POST" action="/__auth">
  <h1>Compendio da Mesa</h1>
  <p>Area restrita. Informe a senha da mesa para continuar.</p>
  ${erro ? '<p class="erro">Senha incorreta.</p>' : ""}
  <input type="password" name="senha" placeholder="Senha" autofocus required autocomplete="current-password">
  <button type="submit">Entrar</button>
</form>
</body>
</html>`;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const segredo = env.SEGREDO || "";

    if (url.pathname === "/__auth" && request.method === "POST") {
      const dados = await request.formData();
      const senha = String(dados.get("senha") || "");
      if (env.SENHA && senha === env.SENHA && segredo) {
        const cookie = await criarCookie(segredo);
        const seguro = url.protocol === "https:" ? "; Secure" : "";
        return new Response(null, {
          status: 303,
          headers: {
            Location: "/",
            "Set-Cookie": `${COOKIE}=${cookie}; Path=/; HttpOnly${seguro}; SameSite=Lax; Max-Age=${DIAS * 86400}`,
          },
        });
      }
      return new Response(paginaLogin(true), {
        status: 401,
        headers: { "Content-Type": "text/html; charset=utf-8" },
      });
    }

    if (url.pathname === "/__logout") {
      return new Response(null, {
        status: 303,
        headers: { Location: "/", "Set-Cookie": `${COOKIE}=; Path=/; Max-Age=0` },
      });
    }

    if (!(await cookieValido(request, segredo))) {
      return new Response(paginaLogin(false), {
        status: 401,
        headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" },
      });
    }

    return env.ASSETS.fetch(request);
  },
};
