# StudyHub – opiskelumateriaalipankki

StudyHub on Pythonilla, Flaskilla ja SQLite-tietokannalla toteutettu opiskelumateriaalien jakamissovellus.

## Sovelluksen toiminnot

- Käyttäjä voi rekisteröityä, kirjautua sisään ja ulos.
- Käyttäjä voi lisätä opiskelumateriaaleja sekä muokata ja poistaa omiaan.
- Kaikki käyttäjät voivat nähdä materiaaleja ja etsiä niitä nimen tai kuvauksen perusteella.
- Materiaalille valitaan aihealue ja tyyppi sekä haluttaessa korkeintaan kolme avainsanaa.
- Käyttäjäsivu näyttää käyttäjän lisäämät materiaalit, materiaalien määrän ja kirjoitettujen kommenttien määrän.
- Kirjautunut käyttäjä voi lisätä kommentteja materiaaleihin sekä muokata ja poistaa omia kommenttejaan.

## Käynnistäminen

Tarvitset Python 3.10+ -version, Flask 3:n ja `sqlite3`-komentorivityökalun.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
sqlite3 studyhub.db < schema.sql
sqlite3 studyhub.db < init.sql
flask --app app run
```

Avaa http://127.0.0.1:5000 selaimessa.

**Jos sinulla on jo aiempi `studyhub.db`, tee siitä varmuuskopio.** Aja sen jälkeen kaksi
`sqlite3 studyhub.db < ...` -komentoa myös olemassa olevalle tietokannalle. `CREATE TABLE IF NOT EXISTS`
sekä `INSERT OR IGNORE` lisäävät vain puuttuvat taulut ja alkuarvot. Nykyisiä käyttäjiä ja
materiaaleja ei poisteta.

**Älä lataa `studyhub.db`-tiedostoa GitHubiin.** Se kuuluu `.gitignore`-sääntöihin.
Tämä on paikalliseen kehityskäyttöön tarkoitettu sovellus. Tuotantokäytössä pitäisi asettaa
ympäristömuuttuja `STUDYHUB_SECRET_KEY` turvalliseksi pysyväksi salaisuudeksi ja käyttää HTTPS:ää.

## Testaus selaimessa

1. Rekisteröidy ja kirjaudu sisään.
2. Lisää materiaali, valitse aihe, tyyppi ja useita avainsanoja. Tarkista tiedot materiaalin sivulla.
3. Muokkaa materiaalia, kokeile hakua ja poista materiaali.
4. Avaa lisääjän nimeä klikkaamalla käyttäjäsivu ja tarkista tilastot sekä materiaaliluettelo.
5. Lisää kommentti materiaaliin ja kokeile muokkaamista sekä poistamista.
6. Luo toinen tunnus ja kokeile nähdä ensimmäisen käyttäjän materiaalit, profiili ja kommentit.
7. Varmista, että toisen käyttäjän materiaaleja tai kommentteja ei voi muokata tai poistaa.
8. Testaa virheelliset syötteet, tyhjä kommentti, liian monta avainsanaa ja CSRF-tunnisteen puuttuminen.

Testit (Python `unittest` ja Flaskin oma test client):

```bash
python3 -m unittest discover -s tests -v
```

## Toteutustapa

- `app.py` – Flask-reitit, lomakkeet, käyttöoikeudet ja CSRF-tarkistukset
- `db.py` – SQLite-tietokantayhteys sekä suorien SQL-kyselyiden apufunktiot
- `users.py`, `materials.py`, `comments.py` – tietokantatoiminnot
- `schema.sql` ja `init.sql` – taulut, viiteavaimet ja luokittelujen alkuarvot
- `templates/` – erilliset HTML/Jinja-sivupohjat
- `static/style.css` – itse kirjoitettu ulkoasu ilman JavaScriptiä
- `tests/` – automaattiset testit

Flaskin lisäksi ei asenneta muita erillisiä Python-kirjastoja. Koodi, taulut ja sarakkeet
on nimetty englanniksi. Syötteet tarkistetaan, SQL-lauseet parametroidaan ja omistajuus
sekä CSRF-tunniste tarkistetaan muutoksia tekevissä pyynnöissä.
