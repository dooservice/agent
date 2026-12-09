# Release notes

What the panel tells a person about each agent release, in every language it speaks. The
technical history is in [CHANGELOG.md](CHANGELOG.md).

Each release has one line per change and language (`- es: …`, `- en: …`, then `pt`, `fr`, `it`,
`de`); a long line continues indented. A release is not signed without its notes, and a text
corrected here reaches the panel at the next signing.

## [1.151.0] — 2026-12-09

- es: Si una actualización empieza mientras otra está en curso, ahora espera a que termine en lugar de fallar.
- en: An update that starts while another is running now waits for it to finish instead of failing.
- pt: Uma atualização que começa enquanto outra está em andamento agora espera que ela termine em vez de falhar.
- fr: Une mise à jour qui démarre pendant qu'une autre est en cours attend désormais qu'elle se termine au lieu d'échouer.
- it: Un aggiornamento che parte mentre un altro è in corso ora aspetta che finisca invece di fallire.
- de: Ein Update, das startet, während ein anderes läuft, wartet jetzt, bis es fertig ist, statt fehlzuschlagen.

## [1.150.0] — 2026-12-09

- es: El agente pide menos permisos en tu servidor e instala menos paquetes; nada cambia en cómo trabajas.
- en: The agent asks for fewer permissions on your server and installs fewer packages; nothing changes in how you work.
- pt: O agente pede menos permissões no seu servidor e instala menos pacotes; nada muda na forma como você trabalha.
- fr: L'agent demande moins de permissions sur votre serveur et installe moins de paquets ; rien ne change dans votre façon de travailler.
- it: L'agente chiede meno permessi sul tuo server e installa meno pacchetti; nulla cambia nel tuo modo di lavorare.
- de: Der Agent braucht weniger Rechte auf deinem Server und installiert weniger Pakete; an deiner Arbeitsweise ändert sich nichts.

## [1.149.0] — 2026-12-09

- es: El servicio que trae el código de tus repositorios al servidor es más ligero; nada cambia en cómo trabajas.
- en: The service that brings your repositories' code to the server is lighter; nothing changes in how you work.
- pt: O serviço que traz o código dos seus repositórios para o servidor ficou mais leve; nada muda na forma como você trabalha.
- fr: Le service qui apporte le code de vos dépôts sur le serveur est plus léger ; rien ne change dans votre façon de travailler.
- it: Il servizio che porta il codice dei tuoi repository sul server è più leggero; nulla cambia nel tuo modo di lavorare.
- de: Der Dienst, der den Code deiner Repositories auf den Server bringt, ist schlanker; an deiner Arbeitsweise ändert sich nichts.

## [1.148.0] — 2026-12-09

- es: Las versiones en prueba solo llegan a los servidores de Dooservice; el resto las recibe cuando ya están probadas.
- en: Versions still being tried out only reach Dooservice's own servers; everyone else gets them once they are proven.
- pt: As versões ainda em teste só chegam aos servidores da Dooservice; os demais as recebem quando já estão comprovadas.
- fr: Les versions encore en test n'arrivent que sur les serveurs de Dooservice ; les autres les reçoivent une fois éprouvées.
- it: Le versioni ancora in prova arrivano solo ai server di Dooservice; gli altri le ricevono quando sono già collaudate.
- de: Versionen, die noch erprobt werden, erreichen nur die Server von Dooservice; alle anderen erhalten sie, sobald sie bewährt sind.

## [1.147.0] — 2026-12-09

- es: Los servidores nuevos se conectan a Dooservice siempre cifrados, como ya lo hacían los existentes.
- en: New servers always connect to Dooservice encrypted, as existing ones already did.
- pt: Os novos servidores se conectam ao Dooservice sempre criptografados, como os existentes já faziam.
- fr: Les nouveaux serveurs se connectent toujours à Dooservice de façon chiffrée, comme le faisaient déjà les serveurs existants.
- it: I nuovi server si collegano a Dooservice sempre cifrati, come già facevano quelli esistenti.
- de: Neue Server verbinden sich immer verschlüsselt mit Dooservice, wie es die bestehenden bereits taten.

## [1.146.0] — 2026-12-02

- es: Una base de datos nueva creada sin contraseña de administrador ya no queda con «admin»: recibe una contraseña aleatoria y entras con «Conectar».
- en: A new database created without an administrator password no longer gets «admin»: it gets a random password, and you sign in with «Connect».
- pt: Um banco de dados novo criado sem senha de administrador não fica mais com «admin»: recebe uma senha aleatória e você entra com «Conectar».
- fr: Une nouvelle base de données créée sans mot de passe administrateur ne reçoit plus «admin» : elle reçoit un mot de passe aléatoire, et vous vous connectez avec «Connecter».
- it: Un nuovo database creato senza password di amministratore non riceve più «admin»: riceve una password casuale e accedi con «Connetti».
- de: Eine neue Datenbank, die ohne Administratorpasswort erstellt wird, erhält nicht mehr «admin»: Sie bekommt ein zufälliges Passwort, und du meldest dich mit «Verbinden» an.

## [1.145.0] — 2026-11-23

- es: Las copias automáticas previas a una actualización ya no ocupan el lugar de tus copias manuales, y borrar un proyecto no se queda a medias.
- en: Automatic backups before an update no longer take the place of your manual backups, and deleting a project no longer stops halfway.
- pt: Os backups automáticos antes de uma atualização não ocupam mais o lugar dos seus backups manuais, e excluir um projeto não fica pela metade.
- fr: Les sauvegardes automatiques avant une mise à jour ne prennent plus la place de vos sauvegardes manuelles, et la suppression d'un projet ne s'arrête plus à mi-chemin.
- it: I backup automatici prima di un aggiornamento non prendono più il posto dei tuoi backup manuali, e l'eliminazione di un progetto non si ferma più a metà.
- de: Automatische Backups vor einem Update nehmen deinen manuellen Backups nicht mehr den Platz weg, und das Löschen eines Projekts bleibt nicht mehr auf halbem Weg stehen.

## [1.144.0] — 2026-11-23

- es: Cada instancia de Odoo tiene ahora su propia red: ya no puede conectarse directamente a otras instancias del mismo servidor.
- en: Each Odoo instance now has its own network: it can no longer connect directly to other instances on the same server.
- pt: Cada instância do Odoo agora tem sua própria rede: não pode mais se conectar diretamente a outras instâncias do mesmo servidor.
- fr: Chaque instance Odoo a désormais son propre réseau : elle ne peut plus se connecter directement aux autres instances du même serveur.
- it: Ogni istanza di Odoo ora ha la propria rete: non può più collegarsi direttamente ad altre istanze dello stesso server.
- de: Jede Odoo-Instanz hat jetzt ihr eigenes Netzwerk: Sie kann sich nicht mehr direkt mit anderen Instanzen auf demselben Server verbinden.

## [1.143.0] — 2026-11-22

- es: El proxy que recibe el tráfico de internet ya no tiene acceso directo a Docker: solo puede leer lo necesario para dirigir cada visita a su instancia.
- en: The proxy that receives internet traffic no longer has direct access to Docker: it can only read what it needs to send each visit to its instance.
- pt: O proxy que recebe o tráfego da internet não tem mais acesso direto ao Docker: só pode ler o necessário para levar cada visita à sua instância.
- fr: Le proxy qui reçoit le trafic d'internet n'a plus d'accès direct à Docker : il ne peut lire que ce qu'il faut pour diriger chaque visite vers son instance.
- it: Il proxy che riceve il traffico da internet non ha più accesso diretto a Docker: può leggere solo ciò che serve per indirizzare ogni visita alla sua istanza.
- de: Der Proxy, der den Internetverkehr empfängt, hat keinen direkten Zugriff mehr auf Docker: Er kann nur lesen, was nötig ist, um jeden Besuch an seine Instanz zu leiten.

## [1.142.0] — 2026-11-22

- es: La consola de cada proyecto ya solo puede ver los repositorios de ese proyecto.
- en: Each project's console can now see only that project's repositories.
- pt: O console de cada projeto agora só pode ver os repositórios desse projeto.
- fr: La console de chaque projet ne peut désormais voir que les dépôts de ce projet.
- it: La console di ogni progetto ora può vedere solo i repository di quel progetto.
- de: Die Konsole jedes Projekts kann jetzt nur noch die Repositories dieses Projekts sehen.

## [1.141.0] — 2026-11-22

- es: Dooservice protege mejor el disco: una copia no empieza si no cabe, una consulta descontrolada no puede llenarlo y el aviso de disco mira también donde están tus bases de datos.
- en: Dooservice protects the disk better: a backup does not start if it does not fit, a runaway query cannot fill it, and the disk warning also watches where your databases are.
- pt: O Dooservice protege melhor o disco: um backup não começa se não couber, uma consulta descontrolada não consegue enchê-lo e o aviso de disco também observa onde estão seus bancos de dados.
- fr: Dooservice protège mieux le disque : une sauvegarde ne démarre pas si elle ne tient pas, une requête incontrôlée ne peut pas le remplir et l'alerte de disque surveille aussi l'emplacement de vos bases de données.
- it: Dooservice protegge meglio il disco: un backup non parte se non ci sta, una query fuori controllo non può riempirlo e l'avviso del disco controlla anche dove si trovano i tuoi database.
- de: Dooservice schützt die Festplatte besser: Ein Backup startet nicht, wenn es nicht passt, eine außer Kontrolle geratene Abfrage kann sie nicht füllen, und die Festplattenwarnung beobachtet auch den Ort deiner Datenbanken.

## [1.140.1] — 2026-11-22

- es: Cada instancia de Odoo queda más aislada: corre sin privilegios del sistema, con un límite de procesos, y su base de datos solo la puede abrir ella misma.
- en: Each Odoo instance is more isolated: it runs without system privileges, with a process limit, and only it can open its database.
- pt: Cada instância do Odoo fica mais isolada: roda sem privilégios do sistema, com limite de processos, e só ela pode abrir seu banco de dados.
- fr: Chaque instance Odoo est mieux isolée : elle tourne sans privilèges système, avec une limite de processus, et elle seule peut ouvrir sa base de données.
- it: Ogni istanza di Odoo è più isolata: gira senza privilegi di sistema, con un limite di processi, e solo lei può aprire il proprio database.
- de: Jede Odoo-Instanz ist stärker isoliert: Sie läuft ohne Systemrechte, mit einem Prozesslimit, und nur sie selbst kann ihre Datenbank öffnen.

## [1.140.0] — 2026-11-22

- es: Cada instancia de Odoo queda más aislada: corre sin privilegios del sistema, con un límite de procesos, y su base de datos solo la puede abrir ella misma.
- en: Each Odoo instance is more isolated: it runs without system privileges, with a process limit, and only it can open its database.
- pt: Cada instância do Odoo fica mais isolada: roda sem privilégios do sistema, com limite de processos, e só ela pode abrir seu banco de dados.
- fr: Chaque instance Odoo est mieux isolée : elle tourne sans privilèges système, avec une limite de processus, et elle seule peut ouvrir sa base de données.
- it: Ogni istanza di Odoo è più isolata: gira senza privilegi di sistema, con un limite di processi, e solo lei può aprire il proprio database.
- de: Jede Odoo-Instanz ist stärker isoliert: Sie läuft ohne Systemrechte, mit einem Prozesslimit, und nur sie selbst kann ihre Datenbank öffnen.

## [1.139.1] — 2026-11-22

- es: Corrige avisos falsos de «prueba de restauración fallida» en copias que estaban bien, y evita que esas copias se detengan al restaurarlas.
- en: Fixes false "restore test failed" notices on backups that were fine, and keeps those backups from stopping when restored.
- pt: Corrige avisos falsos de «teste de restauração com falha» em backups que estavam bons e evita que esses backups parem ao serem restaurados.
- fr: Corrige les fausses alertes « test de restauration échoué » sur des sauvegardes saines et évite que ces sauvegardes s'arrêtent à la restauration.
- it: Corregge i falsi avvisi di «test di ripristino fallito» su backup integri ed evita che questi backup si fermino durante il ripristino.
- de: Behebt falsche Meldungen „Wiederherstellungstest fehlgeschlagen“ bei einwandfreien Backups und verhindert, dass diese Backups beim Wiederherstellen abbrechen.

## [1.139.0] — 2026-11-23

- es: Restaurar una copia ya no pone en riesgo tus datos: se carga aparte y solo reemplaza la instancia si terminó bien. Además, reforzamos la seguridad de cada instancia.
- en: Restoring a backup no longer puts your data at risk: it loads separately and replaces the instance only if it finished well. We also strengthened the security of every instance.
- pt: Restaurar um backup não coloca mais seus dados em risco: ele é carregado à parte e só substitui a instância se terminar bem. Também reforçamos a segurança de cada instância.
- fr: Restaurer une sauvegarde ne met plus vos données en danger : elle est chargée à part et ne remplace l'instance que si tout s'est bien passé. Nous avons aussi renforcé la sécurité de chaque instance.
- it: Ripristinare un backup non mette più a rischio i tuoi dati: viene caricato a parte e sostituisce l'istanza solo se è andato a buon fine. Abbiamo anche rafforzato la sicurezza di ogni istanza.
- de: Das Wiederherstellen eines Backups gefährdet deine Daten nicht mehr: Es wird separat geladen und ersetzt die Instanz nur, wenn alles gut gegangen ist. Außerdem haben wir die Sicherheit jeder Instanz verstärkt.

## [1.138.3] — 2026-11-18

- es: Actualización de seguridad de una dependencia (dnspython).
- en: Security update of a dependency (dnspython).
- pt: Atualização de segurança de uma dependência (dnspython).
- fr: Mise à jour de sécurité d'une dépendance (dnspython).
- it: Aggiornamento di sicurezza di una dipendenza (dnspython).
- de: Sicherheitsupdate einer Abhängigkeit (dnspython).

## [1.138.2] — 2026-11-18

- es: Corrige las instancias de producción con workers que no llegaban a arrancar: sus procesos se reciclaban nada más nacer por un límite de memoria demasiado bajo. Vuelven a los límites propios de Odoo.
- en: Fixes production instances with workers that never finished starting: their processes were recycled as soon as they were born by a memory limit set too low. They are back on Odoo's own limits.
- pt: Corrige as instâncias de produção com workers que não chegavam a iniciar: seus processos eram reciclados assim que nasciam por um limite de memória baixo demais. Voltam aos limites próprios do Odoo.
- fr: Corrige les instances de production avec workers qui n'arrivaient pas à démarrer : leurs processus étaient recyclés dès leur naissance à cause d'une limite de mémoire trop basse. Elles reviennent aux limites propres d'Odoo.
- it: Corregge le istanze di produzione con worker che non riuscivano ad avviarsi: i loro processi venivano riciclati appena nati per un limite di memoria troppo basso. Tornano ai limiti propri di Odoo.
- de: Behebt Produktionsinstanzen mit Workern, die nie fertig starteten: Ihre Prozesse wurden wegen eines zu niedrigen Speicherlimits gleich nach dem Start recycelt. Sie laufen wieder mit Odoos eigenen Limits.

## [1.138.1] — 2026-11-13

- es: Ya no llegan correos de «recuperada» sobre una instancia que sigue caída: tras reiniciarla, solo cuenta como recuperada cuando responde bien durante tres minutos.
- en: No more "recovered" mails about an instance that is still down: after it is restarted, it counts as recovered only once it has answered well for three minutes.
- pt: Não chegam mais e-mails de «recuperada» sobre uma instância que continua fora do ar: depois de reiniciada, ela só conta como recuperada quando responde bem por três minutos.
- fr: Plus de mails « rétablie » pour une instance toujours en panne : après un redémarrage, elle ne compte comme rétablie qu'après avoir bien répondu pendant trois minutes.
- it: Niente più email di «ripristinata» su un'istanza ancora ferma: dopo il riavvio, conta come ripristinata solo quando ha risposto bene per tre minuti.
- de: Keine „wiederhergestellt“-Mails mehr über eine Instanz, die noch ausgefallen ist: Nach einem Neustart gilt sie erst als wiederhergestellt, wenn sie drei Minuten lang gut geantwortet hat.

## [1.138.0] — 2026-11-13

- es: Dooservice puede decir qué consultas hacen lenta tu base de datos y qué tablas grandes se leen sin índice, en el informe de salud y para los agentes de IA.
- en: Dooservice can tell which queries make your database slow and which large tables are read without an index, in the health report and for AI agents.
- pt: O Dooservice pode dizer quais consultas deixam seu banco de dados lento e quais tabelas grandes são lidas sem índice, no relatório de saúde e para os agentes de IA.
- fr: Dooservice peut dire quelles requêtes ralentissent votre base de données et quelles grandes tables sont lues sans index, dans le rapport de santé et pour les agents IA.
- it: Dooservice può dire quali query rallentano il tuo database e quali tabelle grandi vengono lette senza indice, nel rapporto di salute e per gli agenti IA.
- de: Dooservice kann sagen, welche Abfragen deine Datenbank verlangsamen und welche großen Tabellen ohne Index gelesen werden, im Gesundheitsbericht und für KI-Agenten.

## [1.137.0] — 2026-11-13

- es: Cada instancia de Odoo recicla sus procesos antes de quedarse sin memoria, tiene un tope de CPU y se reinicia sola si deja de responder. PostgreSQL se ajusta a la memoria real del servidor y los despliegues de producción vuelven solos a la versión anterior si Odoo no arranca.
- en: Each Odoo instance recycles its processes before running out of memory, has a CPU ceiling and restarts by itself if it stops answering. PostgreSQL is sized to the server's real memory, and production deployments go back to the previous version by themselves if Odoo does not start.
- pt: Cada instância do Odoo recicla seus processos antes de ficar sem memória, tem um limite de CPU e reinicia sozinha se parar de responder. O PostgreSQL se ajusta à memória real do servidor e as implantações de produção voltam sozinhas à versão anterior se o Odoo não iniciar.
- fr: Chaque instance Odoo recycle ses processus avant de manquer de mémoire, a un plafond de CPU et redémarre d'elle-même si elle cesse de répondre. PostgreSQL s'adapte à la mémoire réelle du serveur et les déploiements de production reviennent d'eux-mêmes à la version précédente si Odoo ne démarre pas.
- it: Ogni istanza di Odoo ricicla i suoi processi prima di esaurire la memoria, ha un tetto di CPU e si riavvia da sola se smette di rispondere. PostgreSQL si adatta alla memoria reale del server e i deploy di produzione tornano da soli alla versione precedente se Odoo non si avvia.
- de: Jede Odoo-Instanz recycelt ihre Prozesse, bevor der Speicher ausgeht, hat eine CPU-Obergrenze und startet von selbst neu, wenn sie nicht mehr antwortet. PostgreSQL richtet sich nach dem tatsächlichen Speicher des Servers, und Produktions-Deployments kehren von selbst zur vorherigen Version zurück, wenn Odoo nicht startet.

## [1.136.0] — 2026-11-13

- es: Dooservice ve ahora cuándo una instancia se reinicia en bucle, la mata el sistema por falta de memoria o queda parada, y cuánta CPU y memoria usa cada una.
- en: Dooservice now sees when an instance restarts in a loop, is killed by the system for lack of memory or is left stopped, and how much CPU and memory each one uses.
- pt: O Dooservice agora vê quando uma instância reinicia em loop, é morta pelo sistema por falta de memória ou fica parada, e quanta CPU e memória cada uma usa.
- fr: Dooservice voit désormais quand une instance redémarre en boucle, est tuée par le système faute de mémoire ou reste arrêtée, et combien de CPU et de mémoire chacune utilise.
- it: Dooservice ora vede quando un'istanza si riavvia in loop, viene terminata dal sistema per mancanza di memoria o resta ferma, e quanta CPU e memoria usa ciascuna.
- de: Dooservice erkennt jetzt, wenn eine Instanz in einer Schleife neu startet, vom System wegen Speichermangel beendet wird oder gestoppt bleibt, und wie viel CPU und Speicher jede nutzt.

## [1.135.0] — 2026-11-10

- es: Los agentes de IA conectados a Dooservice pueden trabajar en el código del proyecto en un espacio propio y proponer el cambio como PR, sin tocar ningún entorno.
- en: AI agents connected to Dooservice can work on a project's code in a workspace of their own and propose the change as a pull request, without touching any environment.
- pt: Os agentes de IA conectados ao Dooservice podem trabalhar no código do projeto num espaço próprio e propor a mudança como PR, sem tocar em nenhum ambiente.
- fr: Les agents IA connectés à Dooservice peuvent travailler sur le code du projet dans un espace à eux et proposer le changement en pull request, sans toucher aucun environnement.
- it: Gli agenti IA collegati a Dooservice possono lavorare sul codice del progetto in uno spazio proprio e proporre la modifica come pull request, senza toccare alcun ambiente.
- de: Mit Dooservice verbundene KI-Agenten können in einem eigenen Arbeitsbereich am Code des Projekts arbeiten und die Änderung als Pull Request vorschlagen, ohne eine Umgebung zu berühren.

## [1.134.1] — 2026-11-10

- es: gitd, el servicio de git de cada servidor, pasa a 0.15.1: espacios de trabajo en ramas propias y publicar de nuevo sin pedir otro PR.
- en: gitd, each server's git service, moves to 0.15.1: workspaces on branches of their own, and publishing again without asking for another pull request.
- pt: O gitd, o serviço de git de cada servidor, passa para 0.15.1: espaços de trabalho em branches próprios e publicar de novo sem pedir outro PR.
- fr: gitd, le service git de chaque serveur, passe en 0.15.1 : des espaces de travail sur leurs propres branches, et republier sans demander une autre pull request.
- it: gitd, il servizio git di ogni server, passa a 0.15.1: spazi di lavoro su branch propri e ripubblicare senza chiedere un'altra pull request.
- de: gitd, der Git-Dienst jedes Servers, wechselt auf 0.15.1: Arbeitsbereiche auf eigenen Branches und erneutes Veröffentlichen ohne weiteren Pull Request.

## [1.134.0] — 2026-11-09

- es: Los agentes de IA conectados a Dooservice pueden consultar los datos de Odoo de un entorno; en producción solo leen.
- en: AI agents connected to Dooservice can query an environment's Odoo data; in production they only read.
- pt: Os agentes de IA conectados ao Dooservice podem consultar os dados do Odoo de um ambiente; em produção só leem.
- fr: Les agents IA connectés à Dooservice peuvent consulter les données Odoo d'un environnement ; en production, ils ne font que lire.
- it: Gli agenti IA collegati a Dooservice possono consultare i dati Odoo di un ambiente; in produzione leggono soltanto.
- de: Mit Dooservice verbundene KI-Agenten können die Odoo-Daten einer Umgebung abfragen; in der Produktion lesen sie nur.

## [1.133.1] — 2026-11-01

- es: Actualizaciones de seguridad de librerías internas.
- en: Security updates of internal libraries.
- pt: Atualizações de segurança de bibliotecas internas.
- fr: Mises à jour de sécurité de bibliothèques internes.
- it: Aggiornamenti di sicurezza delle librerie interne.
- de: Sicherheitsupdates interner Bibliotheken.

## [1.133.0] — 2026-11-01

- es: Mejoras internas de comunicación con la plataforma; no cambia nada en tu servidor.
- en: Internal improvements in how the server talks to the platform; nothing changes on your server.
- pt: Melhorias internas na comunicação com a plataforma; nada muda no seu servidor.
- fr: Améliorations internes de la communication avec la plateforme ; rien ne change sur votre serveur.
- it: Miglioramenti interni nella comunicazione con la piattaforma; sul tuo server non cambia nulla.
- de: Interne Verbesserungen in der Kommunikation mit der Plattform; auf deinem Server ändert sich nichts.

## [1.132.0] — 2026-11-01

- es: Cuando algo falla en tu servidor, el panel te dice qué pasó en tu idioma, con el detalle
  técnico aparte.
- en: When something fails on your server, the panel tells you what happened in your language,
  with the technical detail kept apart.
- pt: Quando algo falha no seu servidor, o painel diz o que aconteceu no seu idioma, com o
  detalhe técnico à parte.
- fr: Quand quelque chose échoue sur votre serveur, le panneau vous dit ce qui s'est passé dans
  votre langue, avec le détail technique à part.
- it: Quando qualcosa non va sul tuo server, il pannello ti dice cosa è successo nella tua
  lingua, con il dettaglio tecnico a parte.
- de: Wenn auf deinem Server etwas fehlschlägt, sagt dir das Panel in deiner Sprache, was
  passiert ist, mit dem technischen Detail getrennt davon.

## [1.131.0] — 2026-10-31

- es: La conexión entre tu servidor y Dooservice va cifrada, y cada servidor guarda su propia
  llave: ya no viaja ninguna por la red.
- en: The connection between your server and Dooservice is encrypted, and each server keeps
  its own key: none travels over the network any more.
- pt: A conexão entre o seu servidor e o Dooservice é criptografada, e cada servidor guarda
  sua própria chave: nenhuma trafega mais pela rede.
- fr: La connexion entre votre serveur et Dooservice est chiffrée, et chaque serveur garde sa
  propre clé : aucune ne circule plus sur le réseau.
- it: La connessione tra il tuo server e Dooservice è cifrata, e ogni server conserva la
  propria chiave: nessuna viaggia più in rete.
- de: Die Verbindung zwischen deinem Server und Dooservice ist verschlüsselt, und jeder Server
  behält seinen eigenen Schlüssel: Keiner wird mehr über das Netz übertragen.

## [1.130.2] — 2026-10-31

- es: Las pull requests publicadas desde la consola usan las traducciones comunes de la
  plataforma, en español, inglés, portugués, francés, italiano o alemán.
- en: Pull requests published from the console use the platform's shared translations, in
  Spanish, English, Portuguese, French, Italian or German.
- pt: As pull requests publicadas a partir do console usam as traduções comuns da
  plataforma, em espanhol, inglês, português, francês, italiano ou alemão.
- fr: Les pull requests publiées depuis la console utilisent les traductions communes de la
  plateforme, en espagnol, anglais, portugais, français, italien ou allemand.
- it: Le pull request pubblicate dalla console usano le traduzioni comuni della
  piattaforma, in spagnolo, inglese, portoghese, francese, italiano o tedesco.
- de: Aus der Konsole veröffentlichte Pull Requests nutzen die gemeinsamen Übersetzungen
  der Plattform, auf Spanisch, Englisch, Portugiesisch, Französisch, Italienisch oder
  Deutsch.

## [1.129.0] — 2026-10-31

- es: La descripción de las pull requests que se publican desde la consola sale en tu
  idioma (español, inglés, portugués, francés, italiano o alemán); el título y el código
  siguen en inglés.
- en: The description of pull requests published from the console is in your language
  (Spanish, English, Portuguese, French, Italian or German); the title and the code stay
  in English.

## [1.128.0] — 2026-10-31

- es: Publicar desde la consola abre ahora también las pull requests de los submódulos que
  cambiaron, cada una hacia su rama, enlazadas y diciendo en qué orden fusionarlas. Publicar
  otra vez en la misma sesión actualiza esas mismas pull requests en lugar de abrir otras, y
  cada una dice quién pidió el cambio y qué pruebas se ejecutaron.
- en: Publishing from the console now also opens the pull requests of the submodules that
  changed, each into its own branch, linked and saying in which order to merge them.
  Publishing again in the same session updates those same pull requests instead of opening
  new ones, and each says who asked for the change and which tests were run.

## [1.127.0] — 2026-10-28

- es: Cada Odoo tiene ahora su propia contraseña maestra, que nadie conoce, en lugar de la
  que trae Odoo por defecto. Los entornos de desarrollo la toman al momento; los de
  producción, en su siguiente despliegue.
- en: Each Odoo now has its own master password, known to nobody, instead of Odoo's
  default one. Development environments take it at once; production ones at their next
  deploy.

## [1.126.0] — 2026-10-27

- es: Borrar un proyecto ya no se queda a medias si la base de datos estaba detenida: se
  arranca sola y cada parte se borra aunque otra falle. Además, una copia que todavía se
  está haciendo ya no avisa como si hubiera fallado.
- en: Deleting a project no longer stops halfway when the database was stopped: it starts
  on its own and every part is removed even if another one fails. A backup still running
  no longer warns as if it had failed.

## [1.125.0] — 2026-10-18

- es: Los respaldos son mucho más rápidos y ocupan mucho menos: cada archivo adjunto se sube
  una sola vez y cada noche solo viajan la base de datos y los archivos nuevos. Restaurar y
  clonar ya no descomprimen todo, y «Descargar» prepara el zip en unos minutos.
- en: Backups are much faster and take far less space: each attachment is uploaded once,
  and each night only the database and the new files travel. Restoring and cloning no
  longer unpack everything, and «Download» prepares the zip in a few minutes.

## [1.124.1] — 2026-10-18

- es: Lo que publica la IA de la consola pasa antes por reglas: no puede tocar `.github`,
  `.gitmodules` ni los repositorios de OCA u Odoo, no puede borrar migraciones ni tests, y
  como mucho cambia 50 archivos. Si incumple una, no se sube nada y te dice cuál.
- en: What the console's AI publishes passes rules first: it cannot touch `.github`,
  `.gitmodules` or the OCA and Odoo repositories, cannot delete migrations or tests, and
  changes at most 50 files. If it breaks one, nothing is pushed and it says which.

## [1.124.0] — 2026-10-17

- es: Si tu Odoo de producción deja de responder (por ejemplo, no puede abrir su base de
  datos), recibirás un correo a los tres minutos, y quien entre verá una página de
  Dooservice que reintenta sola.
- en: If your production Odoo stops responding (for example, it cannot open its database),
  you get an email within three minutes, and visitors see a Dooservice page that keeps
  retrying.

## [1.123.0] — 2026-10-17

- es: Mantenimiento interno del servicio que guarda las copias de tus repositorios; en tu
  servidor todo sigue funcionando igual.
- en: Internal maintenance of the service that keeps the copies of your repositories;
  everything on your server keeps working as before.

## [1.122.1] — 2026-10-17

- es: El recolector nocturno ya no borra las claves de despliegue ni las carpetas que guardas
  junto al proyecto; solo quita entornos que ya no existen.
- en: The nightly collector no longer removes deploy keys or folders kept next to a project;
  it only takes out environments that no longer exist.

## [1.122.0] — 2026-10-17

- es: La Capa de negocio se retira. Cuando cada entorno toma su próxima imagen de Odoo, se
  desinstala el módulo «Dooservice» de su base y se borra lo que la capa había dejado en el
  servidor.
- en: The Business layer is retired. As each environment takes its next Odoo image, the
  "Dooservice" module is uninstalled from its database and whatever the layer left on the
  server is removed.

## [1.121.2] — 2026-10-16

- es: «Proponer procesos» y las demás tareas con IA aceptan pequeñas variaciones de formato en
  la respuesta del modelo, como un dato suelto donde se esperaba una lista.
- en: "Propose processes" and the other AI tasks accept small format variations in the model's
  answer, such as a single value where a list was expected.

## [1.121.1] — 2026-10-16

- es: «Proponer procesos» ya no falla cuando la IA rellena por su cuenta datos que pone la
  plataforma, como la versión de la ficha.
- en: "Propose processes" no longer fails when the AI fills in on its own what the platform
  sets, such as the form's version.

## [1.121.0] — 2026-10-16

- es: Llega la Capa de negocio: tus consultas, incidencias y cambios se abren como tickets
  desde el propio Odoo, cada proceso de tu empresa tiene su ficha con sus casos de prueba, y
  todo cambio de configuración se ensaya primero en una copia y se aplica a producción solo
  cuando lo apruebas.
- en: The Business layer arrives: your questions, incidents and changes open as tickets from
  Odoo itself, each process of your company has its form with its test cases, and every
  configuration change is rehearsed on a copy first and applied to production only once you
  approve it.

## [1.120.1] — 2026-10-16

- es: La limpieza automática pasa una vez al día, en el horario de mantenimiento de tu
  servidor. «Limpiar ahora» sigue disponible cuando quieras.
- en: Automatic cleaning runs once a day, in your server's maintenance window. “Clean now”
  is still there whenever you want it.

## [1.120.0] — 2026-10-16

- es: Limpieza automática: cada servidor quita solo lo que dejaron los entornos y proyectos
  borrados (contenedores, bases, carpetas, imágenes y certificados). En el panel, en
  Almacenamiento, verás el historial y podrás limpiar al momento. Además, el módulo del
  asistente de Odoo se actualiza solo cuando un entorno recibe una imagen nueva.
- en: Automatic cleaning: each server removes only what deleted environments and projects
  left behind (containers, databases, folders, images and certificates). In the panel,
  under Storage, you see the history and can clean right away. The Odoo assistant's module
  also updates itself when an environment takes a new image.

## [1.119.1] — 2026-10-16

- es: Arreglado: en algunos servidores, al actualizar el proxy todas las direcciones
  respondían «404 page not found» aunque Odoo funcionaba. Un servidor afectado se arregla
  solo en su ventana de mantenimiento.
- en: Fixed: on some servers, updating the proxy made every address answer “404 page not
  found” while Odoo was working. An affected server fixes itself in its maintenance window.

## [1.119.0] — 2026-10-15

- es: El asistente de Odoo responde con botones: elige una opción, envía o corrige una
  solicitud, mira un gráfico contado con tus permisos o el diagrama del proceso, y valora
  la respuesta. Nada se crea ni se envía sin pulsar un botón que lo diga.
- en: The Odoo assistant answers with buttons: pick an option, send or correct a request,
  see a chart counted with your own access or the process diagram, and rate the answer.
  Nothing is created or sent without pressing a button that says so.

## [1.118.1] — 2026-10-15

- es: «Hecho a mano en Odoo» muestra solo lo creado desde las pantallas de Odoo; ya no
  aparecen las tareas programadas de Odoo ni las del asistente.
- en: “Made by hand in Odoo” shows only what was made from Odoo's screens; Odoo's own
  scheduled actions and the assistant's no longer show there.

## [1.118.0] — 2026-10-15

- es: «Aplicar mantenimiento ahora» en el panel: las piezas compartidas del servidor se
  actualizan cuando quieras, sin esperar el horario. «Abrir instancia» funciona en un
  entorno nuevo desde que se crea, y reinstalar un servidor ya no lo deja reiniciándose.
- en: “Run maintenance now” in the panel: the server's shared pieces update when you want,
  without waiting for the window. “Open instance” works on a new environment as soon as it
  exists, and reinstalling a server no longer leaves it restarting.

## [1.117.0] — 2026-10-15

- es: Páginas de estado: mientras un Odoo se crea, se actualiza, se restaura, arranca, está
  detenido o no existe, quien lo abre ve qué pasa (y cuánto falta) en lugar de un error, y
  entra solo cuando Odoo vuelve a responder. Llegan al proxy de cada servidor en su ventana.
- en: Status pages: while an Odoo is being created, updated, restored or started, is
  stopped, or does not exist, whoever opens it sees what is happening (and how far along)
  instead of an error, and is taken in as soon as Odoo answers. They reach each server's
  proxy in its window.

## [1.116.0] — 2026-10-15

- es: «Conectar» en el panel: entra en el Odoo de un entorno ya con tu usuario (el de tu
  mismo correo), sin escribir la contraseña. A producción solo pueden los administradores.
- en: “Connect” in the panel: sign in to an environment's Odoo as your own user (the one
  with your email), without typing a password. Only admins connect to production.

## [1.115.1] — 2026-10-15

- es: El panel muestra al momento la imagen de Odoo que usa cada entorno tras «Aplicar
  ahora» o un despliegue, sin esperar a la siguiente revisión horaria.
- en: The panel shows at once the Odoo image each environment runs after “Apply now” or a
  deploy, without waiting for the next hourly check.

## [1.115.0] — 2026-10-15

- es: Cerebro del proyecto: los procesos describen cómo trabaja tu empresa en Odoo, con sus
  cifras y su configuración (diarios, planes, niveles de seguimiento), y ya no incluyen
  aplicaciones instaladas que no se usan. Pulsa «Redactar de nuevo» para rehacerlos.
- en: Project brain: processes describe how your company works in Odoo, with its own
  figures and setup (journals, plans, follow-up levels), and no longer include installed
  apps nobody uses. Press “Draft again” to rewrite them.

## [1.114.0] — 2026-10-15

- es: Asistente Dooservice en Odoo: tus usuarios preguntan a Dooservice desde Conversaciones
  cómo funciona la empresa, con respuestas basadas en los procesos que revisó tu consultora.
  Se activa desde el panel, que deja la clave en el servidor sin pasar por la base de datos.
- es: Solicitudes desde Odoo: una vista, un tablero o un informe que pide un usuario se
  construye solo en el entorno de desarrollo, sobre una base sin datos reales, y queda
  listo para que tu consultora lo revise.
- en: Dooservice Assistant in Odoo: your users ask Dooservice in Discuss how the company
  works, with answers based on the processes your consultant reviewed. It is turned on from
  the panel, which leaves the key on the server without going through the database.
- en: Requests from Odoo: a view, board or report a user asks for is built on its own in the
  development environment, on a database without real data, and is ready for your
  consultant to review.
- es: Tu consultora puede activar también solicitudes de avisos, tareas programadas y campos
  nuevos, y pasar a un módulo lo que se creó a mano en Odoo sin tocar tus datos. Siempre
  revisa el código antes de aprobarlas.
- es: El cerebro del proyecto propone mejoras a partir de lo que se preguntó, se pidió y se
  cambió a mano.
- en: Your consultant can also turn on requests for notices, scheduled tasks and new fields,
  and take what was made by hand in Odoo into a module without touching your data. They
  always review the code before approving them.
- es: Al pasar a un módulo lo hecho a mano, el código y las condiciones que escribió alguien en
  Odoo no se envían a la IA: se copian tal cual, y se marcan las líneas que podrían tener una
  contraseña o una clave para que tu consultora las revise.
- en: When what was made by hand goes into a module, the code and conditions somebody wrote
  in Odoo are not sent to the AI: they are copied as they are, and lines that might hold a
  password or a key are flagged for your consultant to review.
- en: The project's brain proposes improvements from what was asked, requested and changed
  by hand.

## [1.113.1] — 2026-10-15

- es: Corrige la 1.113.0: el servidor vuelve a avisar de todo lo que sabe hacer, así que
  siguen funcionando las actualizaciones por horario, «Actualizar ahora», las pruebas de
  restauración y los clones desde una copia.
- en: Fixes 1.113.0: the server again announces everything it can do, so scheduled
  updates, “Update now”, restore tests and clones from a backup keep working.

## [1.113.0] — 2026-10-15

- es: Cerebro del proyecto: el servidor lee cada noche y después de cada despliegue cómo
  está configurada la producción de cada proyecto, sin leer ningún registro, y lo guarda
  en el propio servidor. Se ve en la pestaña Cerebro del proyecto.
- en: Project brain: every night and after each deploy the server reads how each
  project's production is set up, without reading any record, and keeps it on the server
  itself. It shows in the project's Brain tab.

## [1.112.0] — 2026-10-14

- es: Mantenimiento interno del agente; nada cambia en su uso ni en el panel.
- en: Internal maintenance of the agent; nothing changes in how it is used or in the panel.

## [1.111.1] — 2026-10-14

- es: La prueba semanal de restauración funciona también en servidores cuya contraseña de
  base de datos no coincidía con su configuración. No hay que hacer nada en el servidor.
- en: The weekly restore test also works on servers whose database password did not match
  their configuration. Nothing needs doing on the server.

## [1.111.0] — 2026-10-14

- es: Al cerrar una consola, el servidor vuelve a conservar el modo de historial de su
  copia de trabajo (completo o solo las puntas) en lugar de perderlo.
- en: When a console closes, the server keeps its working copy's history mode (full or
  tips only) again instead of losing it.

## [1.110.0] — 2026-10-14

- es: Cada servidor nuevo tiene su propia contraseña de base de datos, generada al
  instalarlo; ya no existe una contraseña por defecto compartida.
- en: Each new server gets its own database password, generated when it is installed;
  there is no longer a shared default password.

## [1.109.0] — 2026-10-13

- es: La prueba semanal de restauración de copias ya no marca como fallidas copias que se
  restauran bien. Si una falla de verdad, la alerta dice qué error tuvo.
- en: The weekly backup restore test no longer marks as failed backups that restore
  fine. When one really fails, the alert says which error it had.

## [1.108.0] — 2026-10-13

- es: Actualizar los submódulos de un proyecto ya no falla la primera vez con «could not
  read … with the key at …». Antes había que pulsar de nuevo para que funcionara.
- en: Updating a project's submodules no longer fails the first time with «could not read
  … with the key at …». Before, it took a second click to go through.

## [1.107.0] — 2026-10-13

- es: Las versiones de Odoo que ofrece el panel salen de la plataforma publicada: una
  versión nueva aparece en cuanto la plataforma trae su imagen, sin actualizar el panel.
  Un proyecto ya no se crea con una versión supuesta si no se indica ninguna.
- en: The Odoo versions the panel offers come from the published platform: a new version
  shows up as soon as the platform carries its image, with no panel update. A project is
  no longer created on an assumed version when none is given.

## [1.106.0] — 2026-10-13

- es: Un servidor recién instalado queda al día desde el primer momento: toma la
  plataforma publicada en cuanto arranca, sin esperar su turno ni la ventana de
  mantenimiento, porque todavía no tiene entornos que cortar.
- en: A server just installed is up to date from the start: it takes the published
  platform as soon as it starts, without waiting for its turn or the maintenance window,
  since it has no environments yet to cut off.
- es: La región de un servidor ya no se rellena con «etc-utc» cuando su zona horaria es
  UTC: queda vacía y el panel dice «sin región».
- en: A server's region is no longer filled in as “etc-utc” when its time zone is UTC: it
  stays empty and the panel says “no region”.

## [1.105.0] — 2026-10-12

- es: Consola en producción, si un dueño la activa en los ajustes de la organización:
  abrirla pide un código que aprueba un administrador del proyecto, y abre en solo
  lectura, con un usuario de base de datos propio de cada sesión. Para cambiar datos se
  pulsa «Permitir cambios», que pide otro código, hace antes una copia de la base y avisa
  a los dueños; todo lo que se ejecuta queda registrado. Nunca se instalan módulos ni se
  publica código desde ahí.
- en: Console on production, when an owner turns it on in the organization settings:
  opening it takes a code an admin of the project approves, and it opens read only, with
  a database user of each session's own. Changing data takes “Allow changes”, which asks
  for another code, backs up the database first and tells the owners; everything run
  there is recorded. Modules are never installed and code is never published from there.

## [1.104.0] — 2026-10-11

- es: Clonación de un entorno a partir de una de sus copias de seguridad completas, además de
  su estado actual.
- en: An environment can be cloned from one of its full backups, as well as from its
  current state.

## [1.103.1] — 2026-10-11

- es: La prueba de restauración semanal ya funciona; antes fallaba en todos los
  servidores sin llegar a restaurar la copia.
- en: The weekly restore test now works; it used to fail on every server before the
  backup was restored.

## [1.103.0] — 2026-10-10

- es: La lista de copias de seguridad indica dónde está cada copia y por qué se
  conserva, y una restauración puede tomar la copia del servidor, de la ubicación
  principal o de la inmutable.
- en: The backup list shows where each copy is and why it is kept, and a restore can
  take the copy from the server, the primary location or the immutable one.

## [1.102.1] — 2026-10-10

- es: Corrige la actualización a 1.102.0, que se deshacía en los servidores con
  respaldos guardados. Trae todo lo de 1.102.0.
- en: Fixes the update to 1.102.0, which was rolled back on servers that had backups
  stored. Brings everything in 1.102.0.

## [1.102.0] — 2026-10-10

- es: Los respaldos se cuidan solos cada hora: las copias que no subieron se reintentan,
  los predeploy caducan a las 24 horas (6 en desarrollo) y una copia sospechosamente
  pequeña ya no desplaza a las buenas.
- en: Backups now look after themselves every hour: uploads that failed are retried,
  pre-deploy backups expire after 24 hours (6 in development) and a suspiciously small
  backup no longer pushes out the good ones.

## [1.101.1] — 2026-10-10

- es: Los pull requests que publica la consola siguen una estructura fija en tu idioma
  (título y secciones) y se firman como Dooservice; los commits de la IA llevan a
  Dooservice como coautor.
- en: Pull requests published from the console follow a fixed structure in your language
  (title and sections) and are signed by Dooservice; commits made by the AI are
  co-authored by Dooservice.

## [1.101.0] — 2026-10-10

- es: Se corrige la actualización de PostgreSQL dentro de su misma versión, que no se
  completaba con las imágenes publicadas a partir del 9 de octubre.
- en: Fixed PostgreSQL updates within the same version, which did not complete with the
  images published from October 9.

## [1.100.0] — 2026-10-10

- es: Las operaciones de mantenimiento comienzan al abrirse la ventana configurada, en lugar
  de hacerlo dentro de la hora siguiente.
- en: Maintenance operations now start when the configured window opens, instead of within
  the following hour.

## [1.99.0] — 2026-10-09

- es: «Actualizar ahora» instala el agente y la plataforma publicada sin esperar a la etapa
  del servidor. Las operaciones que interrumpen el servicio se realizan en la ventana de
  mantenimiento.
- en: “Update now” installs the agent and the published platform without waiting for the
  server's stage. Operations that interrupt service run in the maintenance window.

## [1.98.0] — 2026-10-09

- es: Mayor estabilidad de los entornos de desarrollo: se elimina un bloqueo que podía
  dejarlos sin respuesta ante muchas solicitudes simultáneas.
- en: Improved stability of development environments: a bottleneck that could leave them
  unresponsive under many simultaneous requests has been removed.

## [1.97.0] — 2026-10-09

- es: Configuración de los horarios de actualización de cada servidor desde el panel, en su
  propia zona horaria, con una ventana de mantenimiento y una ventana opcional para el
  agente.
- en: Each server's update schedule can be configured from the panel, in its own time zone,
  with a maintenance window and an optional window for the agent.
- es: Las actualizaciones del agente se aplican en cuanto no hay tareas en curso, sin
  interrupción del servicio.
- en: Agent updates are applied as soon as no tasks are running, with no service
  interruption.
