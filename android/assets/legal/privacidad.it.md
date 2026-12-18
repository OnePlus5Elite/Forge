# Privacy

Versione 2 · 18 ottobre 2026 · Vale per Hefesto 0.7.6 e successive.

## L'essenziale

Hefesto non raccoglie i tuoi dati. Non ha account, non ha contatori d'uso, non ha pubblicità né analisi, e non esiste alcun server del progetto che riceva ciò che fai nell'app. Tutto resta sul tuo telefono, salvo ciò che mandi fuori tu, e qui è scritto, punto per punto, quando succede.

## Cosa si salva sul tuo telefono

- I tuoi progetti, i loro file, le loro chat con l'agente, la loro memoria (MEMORIA.md) e il loro cestino, nello spazio privato dell'app.
- Le tue impostazioni: aspetto, lingua, agente scelto, temi salvati, sfondi e copertine (delle immagini scelte si conserva una copia ridotta).
- Le tue chiavi di IA e delle fonti della Libreria, e l'accesso a GitHub se lo colleghi, cifrati ed esclusi dai backup di Android.
- L'ambiente Linux, gli strumenti dell'Agorà e i modelli che installi.
- Il registro di attività dell'app e le segnalazioni di chiusure impreviste, per poter rivedere un guasto. Non escono da lì se non li invii tu.

Niente di tutto questo viene inviato da nessuna parte da solo. Disinstallando l'app, Android cancella tutto.

## Quando qualcosa esce dal telefono

Solo quando lo chiedi tu, e sempre a chi scegli tu:

- Agente con la tua chiave di IA: la tua richiesta, il contesto del progetto che l'agente deve leggere e gli allegati che gli dai vanno al fornitore di quella chiave (OpenAI, Google, Anthropic, OpenRouter o quello che configuri), secondo le sue condizioni. Hefesto non vede né conserva quella conversazione fuori dal tuo telefono.
- Agenti esterni (Antigravity, OpenCode, ecc.): li installi tu dall'Agorà e parlano con i loro servizi con il tuo account. Valgono le loro condizioni.
- Modelli locali: girano sul telefono. Scaricarli è una connessione a Hugging Face; usarli non si connette a nulla.
- GitHub: clonare, caricare modifiche o aprire pull request usa il tuo account GitHub. Per collegarlo senza mettere segreti nell'app, lo scambio dell'autorizzazione passa da un piccolo intermediario del progetto (un Worker di Cloudflare) che conserva lo stato di quel passaggio per cinque minuti e poi lo cancella; non vede mai il tuo codice né i tuoi file.
- Agorà e Libreria: scaricare uno strumento o un materiale è una connessione al server dove risiede (GitHub, i repository di Ubuntu, Hugging Face, Sketchfab, Pexels, Pixabay, Freesound, Poly Haven…). Le fonti con chiave usano la chiave che hai inserito.
- Controllo nuova versione: una richiesta a GitHub per l'elenco delle versioni pubblicate. Non porta nulla di tuo oltre a ciò che porta qualunque connessione (il tuo indirizzo IP).
- Segnalare un problema: lo invii tu. Include ciò che scrivi, la versione di Hefesto e di Android, il modello del telefono, la memoria, l'agente attivo e le ultime righe del registro. Chiavi, token e password vengono oscurati prima dell'invio, anche se li hai incollati per sbaglio. Vedi il testo completo prima di inviare. Arriva all'email dell'autore tramite un servizio di moduli; puoi anche copiarlo o condividerlo come preferisci invece di inviarlo.
- Sostenere il progetto: il pulsante apre la pagina Ko-fi nel tuo browser. Ciò che accade lì è tra Ko-fi e te.

## Permessi

- Internet: per tutto quanto sopra.
- Microfono: solo per dettare nella chat, con il riconoscimento vocale del tuo telefono. Viene chiesto la prima volta che tocchi il microfono e si può rifiutare: l'app continua a funzionare.
- Notifiche: per avvisarti quando l'agente finisce, chiede un permesso o fallisce, e per continuare a lavorare a schermo spento.
- Fotocamera: Hefesto non chiede il permesso della fotocamera. «Scatta foto» apre l'app fotocamera del telefono e riceve la foto.
- File: Hefesto usa il selettore di Android. Tocca solo i file che scegli di aprire, importare o esportare.
- Installare app: per poter installare gli APK che compili. Sempre tramite l'installatore di Android.
- Senza limiti di batteria (facoltativo): perché Android non interrompa una compilazione o una risposta lunga.

## Minori

Hefesto non è rivolto a minori di 16 anni e non chiede dati a nessuno.

## I tuoi diritti

Poiché Hefesto non conserva tuoi dati da nessuna parte, non c'è nulla da richiedere o cancellare fuori dal tuo telefono. Per cancellare ciò che c'è dentro: elimina i progetti che vuoi, svuota il registro da Impostazioni › Aiuto, o disinstalla l'app. Se hai inviato una segnalazione e vuoi che venga eliminata, scrivi da Impostazioni › Aiuto e viene cancellata.

## Modifiche

Se questo testo cambia, cambiano il suo numero di versione e la sua data, e l'app lo mostra con le novità della versione. Le versioni precedenti restano nella cronologia del repository pubblico.

## Contatto

Impostazioni › Aiuto › Segnala un problema, oppure il repository pubblico di Hefesto su GitHub.
