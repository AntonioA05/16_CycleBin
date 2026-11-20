// Profilo: apre e chiude la lista completa dei badge
const sezioneBadge = document.getElementById("sezione-badge");
const pulsanteBadge = document.getElementById("pulsante-badge");

// Il pulsante esiste solo se ci sono più di 3 badge
if (pulsanteBadge) {
  pulsanteBadge.addEventListener("click", function () {
    sezioneBadge.classList.toggle("aperta");
  });
}