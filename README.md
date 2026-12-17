# Drakkenheim Campaign

Campaign logboek van de Fellowship of the Drink als installeerbare webapp.

- `data.js` bevat alle campagnegegevens en wordt na elke sessie bijgewerkt.
- `index.html` is de app, `sw.js` zorgt dat hij offline werkt.
- `tools/make_icon.py` maakt de app iconen.

## Stijlregels voor de gegevens
- Commerciële app stijl: geen opmerkingen over het verwerkingsproces, bronnen, handschrift of notitieboek.
- Geen losse vraagtekens als onzekerheidsteken. Schrijf onzekerheid uit met "mogelijk". Echte vragen mogen alleen in de open draden.
- Alleen gebaseerd op wat aan tafel gebeurd is, geen informatie uit het bronboek.

Installeren op Android: open de site in Chrome, menu, "App installeren" of "Toevoegen aan startscherm".

## Plaatjes bij items
Plaatjes staan in `img/`. Zet ze klaar met `python3 tools/add_image.py <bestand> <node-id>` (max 1600 px, jpg).
Koppel ze in `data.js` onder `IMG`, bijvoorbeeld `vorrak:[["img/vorrak.jpg","bijschrift"]]`. Meerdere plaatjes per item mag.
Het eerste plaatje verschijnt als miniatuur op de kaart, alle plaatjes bovenaan de notitie. Tikken opent het groot.
