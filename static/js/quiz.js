// Quiz: mostra una domanda alla volta. Le risposte si inviano tutte insieme alla fine
const domande = document.querySelectorAll(".domanda");
const contatore = document.getElementById("contatore");
const avanzamento = document.getElementById("avanzamento");
const tastoAvanti = document.getElementById("avanti");
const tastoConferma = document.getElementById("conferma");
let attuale = 0;

function mostraDomanda() {
  domande.forEach(function (domanda, i) {
    domanda.hidden = i !== attuale;
  });

  const ultima = attuale === domande.length - 1;
  tastoAvanti.hidden = ultima;
  tastoConferma.hidden = !ultima;

  contatore.textContent = "Domanda " + (attuale + 1) + " di " + domande.length;
  avanzamento.style.width = (attuale + 1) / domande.length * 100 + "%";
}

tastoAvanti.addEventListener("click", function () {
  const risposta = domande[attuale].querySelector("input");
  if (!risposta.reportValidity()) {
    return;  // nessuna opzione scelta
  }
  attuale = attuale + 1;
  mostraDomanda();
});

mostraDomanda();
