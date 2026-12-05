/* Relato de leitor: envia o formulário sem sair da página.
   Sem este arquivo o formulário funciona igual — POST comum para o
   FormSubmit, que devolve o leitor à página. Aqui só trocamos a ida e
   volta por um aviso no lugar. Nada é publicado por este script: o relato
   segue por e-mail e só entra no site depois de lido. */
(function () {
  [].slice.call(document.querySelectorAll(".relato-form")).forEach(function (f) {
    var url = f.getAttribute("data-ajax");
    var ok = f.querySelector(".relato-ok");
    var botao = f.querySelector("button[type=submit]");
    if (!url || !window.fetch || !window.FormData) return;
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      if (f.querySelector("[name=_honey]").value) return;   // robô
      var dados = {};
      new FormData(f).forEach(function (v, k) { dados[k] = v; });
      botao.disabled = true;
      ok.hidden = false;
      ok.textContent = "Enviando…";
      fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json", "Accept": "application/json" },
        body: JSON.stringify(dados)
      }).then(function (r) { return r.json(); }).then(function (j) {
        if (String(j.success) !== "true") throw new Error(j.message || "falhou");
        f.reset();
        ok.textContent = "Recebido. Obrigado: lemos cada relato antes de publicar.";
      }).catch(function () {
        ok.textContent = "Não foi possível enviar agora. Tente de novo em instantes, ou escreva pelo e-mail da página de contato.";
      }).then(function () { botao.disabled = false; });
    });
  });
})();
