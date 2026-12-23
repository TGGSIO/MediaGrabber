// Avant le premier affichage : évite un éclair blanc en mode sombre.
// (« #dark » et pas « ?theme= » : .NET change le ? d'une adresse file:// en %3F)
document.documentElement.dataset.theme = location.hash === "#dark" ? "dark" : "light";
