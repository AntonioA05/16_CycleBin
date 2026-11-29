// Anteprima della foto: quando l'utente sceglie o scatta una foto, la mostra nella cornice

const zona = document.getElementById("zona-foto");
const anteprima = document.getElementById("anteprima");
const inputGalleria = document.getElementById("input-galleria");
const inputScatta = document.getElementById("input-scatta");

function mostraAnteprima(input, altroInput) {
  const file = input.files[0];       // il file scelto (il primo e unico)
  if (!file) {
    return;                          // l'utente ha annullato: non fare niente
  }

  altroInput.value = "";             // svuota l'altro input: si invia una sola foto

  anteprima.src = URL.createObjectURL(file);   // indirizzo temporaneo della foto
  zona.classList.add("con-foto");              // il CSS fa il resto
}

inputGalleria.addEventListener("change", function () {
  mostraAnteprima(inputGalleria, inputScatta);
});

inputScatta.addEventListener("change", function () {
  mostraAnteprima(inputScatta, inputGalleria);
});