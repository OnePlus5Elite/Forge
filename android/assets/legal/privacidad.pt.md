# Privacidade

Versão 2 · 18 de outubro de 2026 · Vale para o Hefesto 0.7.6 e posteriores.

## O essencial

O Hefesto não recolhe os teus dados. Não tem contas, não tem contadores de utilização, não tem publicidade nem análise, e não há nenhum servidor do projeto que receba o que fazes na app. Tudo fica no teu telemóvel, salvo o que tu próprio enviares, e aqui está escrito, ponto por ponto, quando isso acontece.

## O que se guarda no teu telemóvel

- Os teus projetos, os seus ficheiros, as suas conversas com o agente, a sua memória (MEMORIA.md) e a sua reciclagem, no armazenamento privado da app.
- As tuas definições: aparência, idioma, agente escolhido, temas que guardes, fundos e capas (guarda-se uma cópia reduzida das imagens que escolhas).
- As tuas chaves de IA e das fontes da Biblioteca, e o acesso ao GitHub se o ligares, cifrados e fora das cópias de segurança do Android.
- O ambiente Linux, as ferramentas da Ágora e os modelos que instales.
- O registo de atividade da app e os relatórios de encerramentos inesperados, para poderes rever uma falha. Não saem dali se não os enviares tu.

Nada disto é enviado para lado nenhum por conta própria. Ao desinstalar a app, o Android apaga tudo.

## Quando algo sai do telemóvel

Só quando tu pedes, e sempre para quem tu escolhes:

- Agente com a tua chave de IA: o teu pedido, o contexto do projeto que o agente precise de ler e os anexos que lhe deres vão para o fornecedor dessa chave (OpenAI, Google, Anthropic, OpenRouter ou o que configurares), sob as condições dele. O Hefesto não vê nem guarda essa conversa fora do teu telemóvel.
- Agentes externos (Antigravity, OpenCode, etc.): instala-los tu a partir da Ágora e falam com os seus próprios serviços com a tua conta. Regem as condições deles.
- Modelos locais: correm no telemóvel. Descarregá-los é uma ligação ao Hugging Face; usá-los não liga a nada.
- GitHub: clonar, enviar alterações ou abrir pull requests usa a tua conta do GitHub. Para a ligar sem meter segredos na app, a troca da autorização passa por um pequeno intermediário do projeto (um Worker da Cloudflare) que guarda o estado desse passo durante cinco minutos e depois o apaga; nunca vê o teu código nem os teus ficheiros.
- Ágora e Biblioteca: descarregar uma ferramenta ou um material é uma ligação ao servidor onde vive (GitHub, os repositórios do Ubuntu, Hugging Face, Sketchfab, Pexels, Pixabay, Freesound, Poly Haven…). As fontes com chave usam a chave que tu puseste.
- Verificar versão nova: uma consulta ao GitHub pela lista de versões publicadas. Não leva nada teu além do que qualquer ligação leva (o teu endereço IP).
- Reportar um problema: envia-lo tu. Inclui o que escreveres, a versão do Hefesto e do Android, o modelo do telemóvel, a memória, o agente ativo e as últimas linhas do registo. As chaves, tokens e palavras-passe são rasurados antes de sair, mesmo que os tenhas colado sem querer. Vês o texto completo antes de enviar. Chega ao correio do autor através de um serviço de formulários; também podes copiá-lo ou partilhá-lo por onde quiseres em vez de o enviar.
- Apoiar o projeto: o botão abre a página do Ko-fi no teu navegador. O que acontecer ali é entre o Ko-fi e tu.

## Permissões

- Internet: para tudo o que está acima.
- Microfone: só para ditar na conversa, com o reconhecedor de voz do teu telemóvel. Pede-se a primeira vez que tocas no microfone e pode ser recusado: a app continua a funcionar.
- Notificações: para te avisar quando o agente termina, pede permissão ou falha, e para continuar a trabalhar com o ecrã apagado.
- Câmara: o Hefesto não pede a permissão de câmara. «Tirar foto» abre a app de câmara do telemóvel e recebe a foto.
- Ficheiros: o Hefesto usa o seletor do Android. Só toca nos ficheiros que escolheres abrir, importar ou exportar.
- Instalar aplicações: para poderes instalar os APK que compiles. Sempre através do instalador do Android.
- Sem limites de bateria (opcional): para que o Android não corte uma compilação ou uma resposta longa.

## Menores

O Hefesto não se destina a menores de 16 anos e não pede dados a ninguém.

## Os teus direitos

Como o Hefesto não guarda dados teus em lado nenhum, não há nada a pedir nem a apagar fora do teu telemóvel. Para apagar o que está dentro: elimina os projetos que quiseres, apaga o registo em Definições › Ajuda, ou desinstala a app. Se enviaste um relatório e queres que seja eliminado, escreve a partir de Definições › Ajuda e é apagado.

## Alterações

Se este texto mudar, muda o seu número de versão e a sua data, e a app mostra-o com as novidades da versão. As versões anteriores ficam no histórico do repositório público.

## Contacto

Definições › Ajuda › Reportar um problema, ou o repositório público do Hefesto no GitHub.
