# Datenschutz

Version 2 · 18. Oktober 2026 · Gilt für Hefesto 0.7.6 und neuer.

## Das Wesentliche

Hefesto sammelt keine Daten von dir. Es gibt keine Konten, keine Nutzungszähler, keine Werbung oder Analyse, und keinen Server des Projekts, der empfängt, was du in der App tust. Alles bleibt auf deinem Telefon, außer dem, was du selbst nach außen schickst – und hier steht Punkt für Punkt, wann das passiert.

## Was auf deinem Telefon gespeichert wird

- Deine Projekte, ihre Dateien, ihre Chats mit dem Agenten, ihr Gedächtnis (MEMORIA.md) und ihr Papierkorb, im privaten Speicher der App.
- Deine Einstellungen: Aussehen, Sprache, gewählter Agent, gespeicherte Themen, Hintergründe und Cover (von gewählten Bildern wird eine verkleinerte Kopie behalten).
- Deine KI-Schlüssel und die Schlüssel der Bibliotheksquellen sowie der GitHub-Zugang, falls du ihn verbindest – verschlüsselt und von Android-Sicherungen ausgenommen.
- Die Linux-Umgebung, die Agora-Werkzeuge und die Modelle, die du installierst.
- Das Aktivitätsprotokoll der App und die Berichte über unerwartete Abstürze, damit du einen Fehler nachsehen kannst. Sie verlassen das Telefon nur, wenn du sie schickst.

Nichts davon wird von selbst irgendwohin gesendet. Beim Deinstallieren löscht Android alles.

## Wann etwas das Telefon verlässt

Nur wenn du es verlangst, und immer an den, den du wählst:

- Agent mit deinem KI-Schlüssel: deine Anfrage, der Projektkontext, den der Agent lesen muss, und die Anhänge, die du ihm gibst, gehen an den Anbieter dieses Schlüssels (OpenAI, Google, Anthropic, OpenRouter oder den, den du einrichtest), zu dessen Bedingungen. Hefesto sieht oder speichert diese Unterhaltung außerhalb deines Telefons nicht.
- Externe Agenten (Antigravity, OpenCode usw.): du installierst sie aus der Agora, und sie sprechen mit ihren eigenen Diensten über dein Konto. Es gelten deren Bedingungen.
- Lokale Modelle: sie laufen auf dem Telefon. Der Download ist eine Verbindung zu Hugging Face; die Nutzung verbindet sich mit nichts.
- GitHub: Klonen, Änderungen hochladen oder Pull Requests öffnen nutzt dein GitHub-Konto. Damit keine Geheimnisse in der App liegen, läuft der Austausch der Autorisierung über einen kleinen Vermittler des Projekts (einen Cloudflare Worker), der den Zustand dieses Schritts fünf Minuten lang hält und dann löscht; er sieht nie deinen Code oder deine Dateien.
- Agora und Bibliothek: ein Werkzeug oder Material herunterzuladen ist eine Verbindung zu dem Server, auf dem es liegt (GitHub, die Ubuntu-Repositories, Hugging Face, Sketchfab, Pexels, Pixabay, Freesound, Poly Haven …). Quellen mit Schlüssel nutzen den Schlüssel, den du eingetragen hast.
- Auf neue Version prüfen: eine Abfrage an GitHub nach der Liste der veröffentlichten Versionen. Sie trägt nichts von dir außer dem, was jede Verbindung trägt (deine IP-Adresse).
- Ein Problem melden: du schickst es. Es enthält, was du schreibst, die Hefesto- und Android-Version, das Telefonmodell, den Speicher, den aktiven Agenten und die letzten Zeilen des Protokolls. Schlüssel, Tokens und Passwörter werden vor dem Senden geschwärzt, auch wenn du sie versehentlich eingefügt hast. Du siehst den vollständigen Text vor dem Senden. Er erreicht die E-Mail des Autors über einen Formulardienst; du kannst ihn auch kopieren oder beliebig teilen, statt ihn zu senden.
- Das Projekt unterstützen: der Knopf öffnet die Ko-fi-Seite in deinem Browser. Was dort passiert, ist zwischen Ko-fi und dir.

## Berechtigungen

- Internet: für alles oben.
- Mikrofon: nur zum Diktieren im Chat, mit der Spracherkennung deines Telefons. Wird beim ersten Tippen auf das Mikrofon erbeten und kann abgelehnt werden: die App funktioniert weiter.
- Benachrichtigungen: um dich zu informieren, wenn der Agent fertig ist, um Erlaubnis bittet oder scheitert, und um bei ausgeschaltetem Bildschirm weiterzuarbeiten.
- Kamera: Hefesto fragt nicht nach der Kameraberechtigung. „Foto aufnehmen“ öffnet die Kamera-App des Telefons und erhält das Foto.
- Dateien: Hefesto nutzt die Android-Auswahl. Es berührt nur Dateien, die du öffnest, importierst oder exportierst.
- Apps installieren: damit du die von dir gebauten APKs installieren kannst. Immer über den Android-Installer.
- Keine Akku-Grenzen (optional): damit Android einen Build oder eine lange Antwort nicht abbricht.

## Minderjährige

Hefesto richtet sich nicht an Personen unter 16 Jahren und fragt niemanden nach Daten.

## Deine Rechte

Da Hefesto nirgends Daten von dir aufbewahrt, gibt es außerhalb deines Telefons nichts zu verlangen oder zu löschen. Um zu löschen, was drin ist: entferne die gewünschten Projekte, lösche das Protokoll in Einstellungen › Hilfe oder deinstalliere die App. Wenn du einen Bericht geschickt hast und ihn gelöscht haben willst, schreib über Einstellungen › Hilfe, und er wird entfernt.

## Änderungen

Ändert sich dieser Text, ändern sich seine Versionsnummer und sein Datum, und die App zeigt es mit den Neuigkeiten der Version. Frühere Versionen bleiben in der Historie des öffentlichen Repositories.

## Kontakt

Einstellungen › Hilfe › Problem melden, oder das öffentliche Hefesto-Repository auf GitHub.
