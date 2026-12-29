// Avant le premier affichage : évite un éclair blanc en mode sombre.
// (« #dark » et pas « ?theme= » : .NET change le ? d'une adresse file:// en %3F)
{
  const [theme, system] = location.hash.slice(1).split(",");
  document.documentElement.dataset.theme = theme === "dark" ? "dark" : "light";
  if (system) document.documentElement.dataset.os = system;
}
