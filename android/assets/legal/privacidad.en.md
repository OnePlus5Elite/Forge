# Privacy

Version 2 · 18 October 2026 · Applies to Hefesto 0.7.6 and later.

## The essentials

Hefesto does not collect your data. It has no accounts, no usage counters, no advertising or analytics, and there is no project server that receives what you do in the app. Everything stays on your phone except what you send out yourself, and here it is written, point by point, when that happens.

## What is stored on your phone

- Your projects, their files, their chats with the agent, their memory (MEMORIA.md) and their trash, in the app's private storage.
- Your settings: appearance, language, chosen agent, themes you save, backgrounds and covers (a reduced copy of the images you pick is kept).
- Your AI keys and Library source keys, and GitHub access if you connect it, encrypted and excluded from Android backups.
- The Linux environment, the Agora tools and the models you install.
- The app's activity log and crash reports, so you can look into a failure. They do not leave unless you send them.

None of this is sent anywhere on its own. When you uninstall the app, Android deletes it all.

## When something leaves the phone

Only when you ask, and always to whom you choose:

- Agent with your AI key: your request, the project context the agent needs to read and the attachments you give it go to the provider of that key (OpenAI, Google, Anthropic, OpenRouter or whichever you configure), under its terms. Hefesto does not see or keep that conversation outside your phone.
- External agents (Antigravity, OpenCode, etc.): you install them from the Agora and they talk to their own services with your account. Their terms apply.
- Local models: they run on the phone. Downloading them is a connection to Hugging Face; using them connects to nothing.
- GitHub: cloning, pushing changes or opening pull requests uses your GitHub account. To connect it without putting secrets in the app, the authorization exchange goes through a small project intermediary (a Cloudflare Worker) that keeps the state of that step for five minutes and then deletes it; it never sees your code or your files.
- Agora and Library: downloading a tool or an asset is a connection to the server where it lives (GitHub, the Ubuntu repositories, Hugging Face, Sketchfab, Pexels, Pixabay, Freesound, Poly Haven…). Sources with a key use the key you entered.
- Checking for a new version: one query to GitHub for the list of published releases. It carries nothing of yours beyond what any connection carries (your IP address).
- Reporting a problem: you send it. It includes what you write, the Hefesto and Android versions, the phone model, memory, the active agent and the last lines of the log. Keys, tokens and passwords are redacted before it leaves, even if you pasted them by mistake. You see the full text before sending. It reaches the author's email through a form service; you can also copy or share it any way you like instead of sending it.
- Supporting the project: the button opens the Ko-fi page in your browser. What happens there is between Ko-fi and you.

## Permissions

- Internet: for everything above.
- Microphone: only to dictate in the chat, with your phone's speech recognizer. It is requested the first time you tap the microphone and can be refused: the app keeps working.
- Notifications: to tell you when the agent finishes, asks for permission or fails, and to keep working with the screen off.
- Camera: Hefesto does not request the camera permission. "Take photo" opens the phone's camera app and receives the picture.
- Files: Hefesto uses the Android picker. It only touches the files you choose to open, import or export.
- Install apps: so you can install the APKs you build. Always through the Android installer.
- No battery limits (optional): so Android does not cut off a build or a long answer.

## Minors

Hefesto is not aimed at people under 16 and asks no one for data.

## Your rights

Since Hefesto keeps none of your data anywhere, there is nothing to request or delete outside your phone. To delete what is inside: remove the projects you want, clear the log from Settings › Help, or uninstall the app. If you sent a report and want it deleted, write from Settings › Help and it is removed.

## Changes

If this text changes, its version number and date change, and the app shows it with the release notes. Previous versions remain in the public repository's history.

## Contact

Settings › Help › Report a problem, or Hefesto's public repository on GitHub.
