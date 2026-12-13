// Controle de acesso do compêndio.
//
// Este arquivo roda no navegador. Ele esconde o conteúdo até que duas coisas
// aconteçam: a senha da mesa ser confirmada e a API de verificação de compra
// responder que o usuário tem direito ao material.
//
// Importante: por ser um site estático, isto é uma trava visual, não uma
// proteção de servidor. Quem abrir o código-fonte da página ainda vê o HTML.
// Para proteção real, o site precisa ficar atrás de Cloudflare Access ou
// equivalente.

(function () {
  var CONFIG = {
    // Endereço da API que confirma a compra do livro. Deixe vazio enquanto a
    // integração com a Jambo não existir: sem ele, o acesso fica bloqueado.
    apiUrl: "",
    // Hash SHA-256 da senha da mesa. Gere com:
    //   crypto.subtle.digest("SHA-256", new TextEncoder().encode("sua-senha"))
    // Enquanto estiver vazio, nenhuma senha é aceita.
    senhaHash: "",
    chaveSessao: "ordem-acesso",
    minutosSessao: 120
  };

  function minutosRestantes(dados) {
    return Math.round((dados.expira - Date.now()) / 60000);
  }

  function sessaoValida() {
    try {
      var dados = JSON.parse(sessionStorage.getItem(CONFIG.chaveSessao) || "null");
      if (!dados || !dados.expira) {
        return false;
      }
      return dados.expira > Date.now();
    } catch (erro) {
      return false;
    }
  }

  async function hashSenha(senha) {
    var bytes = new TextEncoder().encode(senha);
    var digest = await crypto.subtle.digest("SHA-256", bytes);
    return Array.from(new Uint8Array(digest))
      .map(function (b) {
        return b.toString(16).padStart(2, "0");
      })
      .join("");
  }

  async function verificarCompra(email, senha) {
    if (!CONFIG.apiUrl) {
      throw new Error("API de verificação ainda não configurada.");
    }
    var resposta = await fetch(CONFIG.apiUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: email, senha: senha })
    });
    if (!resposta.ok) {
      throw new Error("Não foi possível verificar a compra.");
    }
    var dados = await resposta.json();
    if (!dados || dados.autorizado !== true) {
      throw new Error("Compra não encontrada para este e-mail.");
    }
    return dados;
  }

  function montarTela() {
    var caixa = document.createElement("div");
    caixa.id = "acesso";
    caixa.innerHTML =
      "<h1>Compêndio da Mesa</h1>" +
      '<p>Área restrita. Informe a senha da mesa e o e-mail usado na compra do livro.</p>' +
      '<form id="acesso-form">' +
      '<label>Senha<input type="password" id="acesso-senha" autocomplete="current-password" required></label>' +
      '<label>E-mail<input type="email" id="acesso-email" autocomplete="email" required></label>' +
      '<button type="submit" id="acesso-enviar">Entrar</button>' +
      "</form>" +
      '<p class="acesso-erro" id="acesso-erro" hidden></p>';
    document.body.appendChild(caixa);

    caixa.querySelector("#acesso-form").addEventListener("submit", async function (evento) {
      evento.preventDefault();
      var erro = caixa.querySelector("#acesso-erro");
      var botao = caixa.querySelector("#acesso-enviar");
      var senha = caixa.querySelector("#acesso-senha").value;
      var email = caixa.querySelector("#acesso-email").value;
      erro.hidden = true;
      botao.disabled = true;
      botao.textContent = "Verificando…";

      try {
        if (!CONFIG.senhaHash) {
          throw new Error("Senha do site não configurada em acesso.js.");
        }
        var hash = await hashSenha(senha);
        if (hash !== CONFIG.senhaHash) {
          throw new Error("Senha incorreta.");
        }
        await verificarCompra(email, senha);
        sessionStorage.setItem(
          CONFIG.chaveSessao,
          JSON.stringify({ email: email, expira: Date.now() + CONFIG.minutosSessao * 60000 })
        );
        liberar();
      } catch (falha) {
        erro.textContent = falha.message;
        erro.hidden = false;
      } finally {
        botao.disabled = false;
        botao.textContent = "Entrar";
      }
    });
  }

  function liberar() {
    document.body.classList.add("acesso-ok");
    var caixa = document.getElementById("acesso");
    if (caixa) {
      caixa.remove();
    }
  }

  if (sessaoValida()) {
    liberar();
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", montarTela);
  } else {
    montarTela();
  }
})();
