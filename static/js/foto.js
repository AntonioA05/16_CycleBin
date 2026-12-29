// Anteprima della foto: quando l'utente sceglie o scatta una foto, la mostra nella cornice

const zona = document.getElementById("zona-foto");
const anteprima = document.getElementById("anteprima");
const inputGalleria = document.getElementById("input-galleria");
const inputScatta = document.getElementById("input-scatta");

function mostraAnteprima(input, altroInput) {
  const file = input.files[0];
  if (!file) {
    return;  // annullato
  }

  altroInput.value = "";  // si invia una sola foto

  anteprima.src = URL.createObjectURL(file);
  zona.classList.add("con-foto");
}

inputGalleria.addEventListener("change", function () {
  mostraAnteprima(inputGalleria, inputScatta);
});

inputScatta.addEventListener("change", function () {
  mostraAnteprima(inputScatta, inputGalleria);
});

// Attesa: quando si preme Analizza copre la pagina e blocca il tasto
const attesa = document.getElementById("attesa");
const form = document.querySelector(".tasti-foto");
const tastoAnalizza = document.querySelector(".pulsante-analizza");

form.addEventListener("submit", function () {
  attesa.classList.add("visibile");
  tastoAnalizza.disabled = true;  // niente doppio invio
});

// Se l'utente torna indietro con il browser, la pagina deve essere di nuovo usabile
window.addEventListener("pageshow", function () {
  attesa.classList.remove("visibile");
  tastoAnalizza.disabled = false;
});
