# Changelog

All notable changes to `dooservice-agent` are documented here.

## [1.146.0] — 2026-12-02

### Novedades
- es: Una base de datos nueva creada sin contraseña de administrador ya no queda con «admin»: recibe una contraseña aleatoria y entras con «Conectar».
- en: A new database created without an administrator password no longer gets «admin»: it gets a random password, and you sign in with «Connect».
- pt: Um banco de dados novo criado sem senha de administrador não fica mais com «admin»: recebe uma senha aleatória e você entra com «Conectar».
- fr: Une nouvelle base de données créée sans mot de passe administrateur ne reçoit plus «admin» : elle reçoit un mot de passe aléatoire, et vous vous connectez avec «Connecter».
- it: Un nuovo database creato senza password di amministratore non riceve più «admin»: riceve una password casuale e accedi con «Connetti».
- de: Eine neue Datenbank, die ohne Administratorpasswort erstellt wird, erhält nicht mehr «admin»: Sie bekommt ein zufälliges Passwort, und du meldest dich mit «Verbinden» an.

### Security
- Core 3.59.0: a database nobody gave an administrator password for gets a random one, never `admin`; dnspython 2.9.2.

## [1.145.0] — 2026-11-23

### Novedades
- es: Las copias automáticas previas a una actualización ya no ocupan el lugar de tus copias manuales, y borrar un proyecto no se queda a medias.
- en: Automatic backups before an update no longer take the place of your manual backups, and deleting a project no longer stops halfway.
- pt: Os backups automáticos antes de uma atualização não ocupam mais o lugar dos seus backups manuais, e excluir um projeto não fica pela metade.
- fr: Les sauvegardes automatiques avant une mise à jour ne prennent plus la place de vos sauvegardes manuelles, et la suppression d'un projet ne s'arrête plus à mi-chemin.
- it: I backup automatici prima di un aggiornamento non prendono più il posto dei tuoi backup manuali, e l'eliminazione di un progetto non si ferma più a metà.
- de: Automatische Backups vor einem Update nehmen deinen manuellen Backups nicht mehr den Platz weg, und das Löschen eines Projekts bleibt nicht mehr auf halbem Weg stehen.

### Fixed
- Core 3.58.0: backups before a renewal or rebuild are not manual ones, and a role with grants elsewhere no longer stops a project's removal.

## [1.144.0] — 2026-11-23

### Novedades
- es: Cada instancia de Odoo tiene ahora su propia red: ya no puede conectarse directamente a otras instancias del mismo servidor.
- en: Each Odoo instance now has its own network: it can no longer connect directly to other instances on the same server.
- pt: Cada instância do Odoo agora tem sua própria rede: não pode mais se conectar diretamente a outras instâncias do mesmo servidor.
- fr: Chaque instance Odoo a désormais son propre réseau : elle ne peut plus se connecter directement aux autres instances du même serveur.
- it: Ogni istanza di Odoo ora ha la propria rete: non può più collegarsi direttamente ad altre istanze dello stesso server.
- de: Jede Odoo-Instanz hat jetzt ihr eigenes Netzwerk: Sie kann sich nicht mehr direkt mit anderen Instanzen auf demselben Server verbinden.

### Security
- Core 3.57.0: each environment on a network of its own. At start the agent puts the pooler and the proxy on every one and removes those of environments that are gone.

## [1.143.0] — 2026-11-22

### Novedades
- es: El proxy que recibe el tráfico de internet ya no tiene acceso directo a Docker: solo puede leer lo necesario para dirigir cada visita a su instancia.
- en: The proxy that receives internet traffic no longer has direct access to Docker: it can only read what it needs to send each visit to its instance.
- pt: O proxy que recebe o tráfego da internet não tem mais acesso direto ao Docker: só pode ler o necessário para levar cada visita à sua instância.
- fr: Le proxy qui reçoit le trafic d'internet n'a plus d'accès direct à Docker : il ne peut lire que ce qu'il faut pour diriger chaque visite vers son instance.
- it: Il proxy che riceve il traffico da internet non ha più accesso diretto a Docker: può leggere solo ciò che serve per indirizzare ogni visita alla sua istanza.
- de: Der Proxy, der den Internetverkehr empfängt, hat keinen direkten Zugriff mehr auf Docker: Er kann nur lesen, was nötig ist, um jeden Besuch an seine Instanz zu leiten.

### Security
- Core 3.56.0: Traefik reads Docker through a read-only proxy, `docker-api`, pinned in the platform.

## [1.142.0] — 2026-11-22

### Novedades
- es: La consola de cada proyecto ya solo puede ver los repositorios de ese proyecto.
- en: Each project's console can now see only that project's repositories.
- pt: O console de cada projeto agora só pode ver os repositórios desse projeto.
- fr: La console de chaque projet ne peut désormais voir que les dépôts de ce projet.
- it: La console di ogni progetto ora può vedere solo i repository di quel progetto.
- de: Die Konsole jedes Projekts kann jetzt nur noch die Repositories dieses Projekts sehen.

### Security
- Core 3.55.0: a console mounts only the git pools its project can read.

## [1.141.0] — 2026-11-22

### Novedades
- es: Dooservice protege mejor el disco: una copia no empieza si no cabe, una consulta descontrolada no puede llenarlo y el aviso de disco mira también donde están tus bases de datos.
- en: Dooservice protects the disk better: a backup does not start if it does not fit, a runaway query cannot fill it, and the disk warning also watches where your databases are.
- pt: O Dooservice protege melhor o disco: um backup não começa se não couber, uma consulta descontrolada não consegue enchê-lo e o aviso de disco também observa onde estão seus bancos de dados.
- fr: Dooservice protège mieux le disque : une sauvegarde ne démarre pas si elle ne tient pas, une requête incontrôlée ne peut pas le remplir et l'alerte de disque surveille aussi l'emplacement de vos bases de données.
- it: Dooservice protegge meglio il disco: un backup non parte se non ci sta, una query fuori controllo non può riempirlo e l'avviso del disco controlla anche dove si trovano i tuoi database.
- de: Dooservice schützt die Festplatte besser: Ein Backup startet nicht, wenn es nicht passt, eine außer Kontrolle geratene Abfrage kann sie nicht füllen, und die Festplattenwarnung beobachtet auch den Ort deiner Datenbanken.

### Fixed
- Core 3.54.0: backups check they fit, and each role has a ceiling of temporary files.
- The heartbeat reports the fuller of the system disk and the one Docker keeps its data on.

## [1.140.1] — 2026-11-22

### Novedades
- es: Cada instancia de Odoo queda más aislada: corre sin privilegios del sistema, con un límite de procesos, y su base de datos solo la puede abrir ella misma.
- en: Each Odoo instance is more isolated: it runs without system privileges, with a process limit, and only it can open its database.
- pt: Cada instância do Odoo fica mais isolada: roda sem privilégios do sistema, com limite de processos, e só ela pode abrir seu banco de dados.
- fr: Chaque instance Odoo est mieux isolée : elle tourne sans privilèges système, avec une limite de processus, et elle seule peut ouvrir sa base de données.
- it: Ogni istanza di Odoo è più isolata: gira senza privilegi di sistema, con un limite di processi, e solo lei può aprire il proprio database.
- de: Jede Odoo-Instanz ist stärker isoliert: Sie läuft ohne Systemrechte, mit einem Prozesslimit, und nur sie selbst kann ihre Datenbank öffnen.

### Fixed
- The agent's start reaches the database isolation of core 3.53.0. 1.140.0 was tagged with a wrong attribute; its build failed and it was never published.

## [1.140.0] — 2026-11-22

### Novedades
- es: Cada instancia de Odoo queda más aislada: corre sin privilegios del sistema, con un límite de procesos, y su base de datos solo la puede abrir ella misma.
- en: Each Odoo instance is more isolated: it runs without system privileges, with a process limit, and only it can open its database.
- pt: Cada instância do Odoo fica mais isolada: roda sem privilégios do sistema, com limite de processos, e só ela pode abrir seu banco de dados.
- fr: Chaque instance Odoo est mieux isolée : elle tourne sans privilèges système, avec une limite de processus, et elle seule peut ouvrir sa base de données.
- it: Ogni istanza di Odoo è più isolata: gira senza privilegi di sistema, con un limite di processi, e solo lei può aprire il proprio database.
- de: Jede Odoo-Instanz ist stärker isoliert: Sie läuft ohne Systemrechte, mit einem Prozesslimit, und nur sie selbst kann ihre Datenbank öffnen.

### Security
- Core 3.53.0: Odoo confined, with a ceiling of processes, and each database open only to its own role; the agent closes the existing ones when it starts.

## [1.139.1] — 2026-11-22

### Novedades
- es: Corrige avisos falsos de «prueba de restauración fallida» en copias que estaban bien, y evita que esas copias se detengan al restaurarlas.
- en: Fixes false "restore test failed" notices on backups that were fine, and keeps those backups from stopping when restored.
- pt: Corrige avisos falsos de «teste de restauração com falha» em backups que estavam bons e evita que esses backups parem ao serem restaurados.
- fr: Corrige les fausses alertes « test de restauration échoué » sur des sauvegardes saines et évite que ces sauvegardes s'arrêtent à la restauration.
- it: Corregge i falsi avvisi di «test di ripristino fallito» su backup integri ed evita che questi backup si fermino durante il ripristino.
- de: Behebt falsche Meldungen „Wiederherstellungstest fehlgeschlagen“ bei einwandfreien Backups und verhindert, dass diese Backups beim Wiederherstellen abbrechen.

### Fixed
- Core 3.52.1: a dump's grants to a role that is not there no longer fail a restore or its test.

## [1.139.0] — 2026-11-23

### Novedades
- es: Restaurar una copia ya no pone en riesgo tus datos: se carga aparte y solo reemplaza la instancia si terminó bien. Además, reforzamos la seguridad de cada instancia.
- en: Restoring a backup no longer puts your data at risk: it loads separately and replaces the instance only if it finished well. We also strengthened the security of every instance.
- pt: Restaurar um backup não coloca mais seus dados em risco: ele é carregado à parte e só substitui a instância se terminar bem. Também reforçamos a segurança de cada instância.
- fr: Restaurer une sauvegarde ne met plus vos données en danger : elle est chargée à part et ne remplace l'instance que si tout s'est bien passé. Nous avons aussi renforcé la sécurité de chaque instance.
- it: Ripristinare un backup non mette più a rischio i tuoi dati: viene caricato a parte e sostituisce l'istanza solo se è andato a buon fine. Abbiamo anche rafforzato la sicurezza di ogni istanza.
- de: Das Wiederherstellen eines Backups gefährdet deine Daten nicht mehr: Es wird separat geladen und ersetzt die Instanz nur, wenn alles gut gegangen ist. Außerdem haben wir die Sicherheit jeder Instanz verstärkt.

### Security
- Core 3.52.0: `odoo.conf` read only in the container and handled without following links, restore tests in a sealed PostgreSQL, and Connect links bound to one environment.

### Fixed
- Core 3.52.0: restores load beside the real data and swap in only when whole, also from Odoo zips, and backups with pgvector restore.

## [1.138.3] — 2026-11-18

### Novedades
- es: Actualización de seguridad de una dependencia (dnspython).
- en: Security update of a dependency (dnspython).
- pt: Atualização de segurança de uma dependência (dnspython).
- fr: Mise à jour de sécurité d'une dépendance (dnspython).
- it: Aggiornamento di sicurezza di una dipendenza (dnspython).
- de: Sicherheitsupdate einer Abhängigkeit (dnspython).

### Security
- dnspython 2.9.2 (GHSA-vvf4-9x63-8xvv).

## [1.138.2] — 2026-11-18

### Novedades
- es: Corrige las instancias de producción con workers que no llegaban a arrancar: sus procesos se reciclaban nada más nacer por un límite de memoria demasiado bajo. Vuelven a los límites propios de Odoo.
- en: Fixes production instances with workers that never finished starting: their processes were recycled as soon as they were born by a memory limit set too low. They are back on Odoo's own limits.
- pt: Corrige as instâncias de produção com workers que não chegavam a iniciar: seus processos eram reciclados assim que nasciam por um limite de memória baixo demais. Voltam aos limites próprios do Odoo.
- fr: Corrige les instances de production avec workers qui n'arrivaient pas à démarrer : leurs processus étaient recyclés dès leur naissance à cause d'une limite de mémoire trop basse. Elles reviennent aux limites propres d'Odoo.
- it: Corregge le istanze di produzione con worker che non riuscivano ad avviarsi: i loro processi venivano riciclati appena nati per un limite di memoria troppo basso. Tornano ai limiti propri di Odoo.
- de: Behebt Produktionsinstanzen mit Workern, die nie fertig starteten: Ihre Prozesse wurden wegen eines zu niedrigen Speicherlimits gleich nach dem Start recycelt. Sie laufen wieder mit Odoos eigenen Limits.

### Fixed
- Core 3.51.2: `limit_memory_soft` and `limit_memory_hard` back at Odoo's 2048 and 2560 MB, which are measured in virtual memory. Every `odoo.conf` is written again at start.

## [1.138.1] — 2026-11-13

### Novedades
- es: Ya no llegan correos de «recuperada» sobre una instancia que sigue caída: tras reiniciarla, solo cuenta como recuperada cuando responde bien durante tres minutos.
- en: No more "recovered" mails about an instance that is still down: after it is restarted, it counts as recovered only once it has answered well for three minutes.
- pt: Não chegam mais e-mails de «recuperada» sobre uma instância que continua fora do ar: depois de reiniciada, ela só conta como recuperada quando responde bem por três minutos.
- fr: Plus de mails « rétablie » pour une instance toujours en panne : après un redémarrage, elle ne compte comme rétablie qu'après avoir bien répondu pendant trois minutes.
- it: Niente più email di «ripristinata» su un'istanza ancora ferma: dopo il riavvio, conta come ripristinata solo quando ha risposto bene per tre minuti.
- de: Keine „wiederhergestellt“-Mails mehr über eine Instanz, die noch ausgefallen ist: Nach einem Neustart gilt sie erst als wiederhergestellt, wenn sie drei Minuten lang gut geantwortet hat.

### Fixed
- Core 3.51.1: an instance that failed stays failing through its own restart until it answers well for three minutes.

## [1.138.0] — 2026-11-13

### Novedades
- es: Dooservice puede decir qué consultas hacen lenta tu base de datos y qué tablas grandes se leen sin índice, en el informe de salud y para los agentes de IA.
- en: Dooservice can tell which queries make your database slow and which large tables are read without an index, in the health report and for AI agents.
- pt: O Dooservice pode dizer quais consultas deixam seu banco de dados lento e quais tabelas grandes são lidas sem índice, no relatório de saúde e para os agentes de IA.
- fr: Dooservice peut dire quelles requêtes ralentissent votre base de données et quelles grandes tables sont lues sans index, dans le rapport de santé et pour les agents IA.
- it: Dooservice può dire quali query rallentano il tuo database e quali tabelle grandi vengono lette senza indice, nel rapporto di salute e per gli agenti IA.
- de: Dooservice kann sagen, welche Abfragen deine Datenbank verlangsamen und welche großen Tabellen ohne Index gelesen werden, im Gesundheitsbericht und für KI-Agenten.

### Added
- Core 3.51.0: `query.db_health` also reports the statements that took the database's time and the large tables read without an index.

## [1.137.0] — 2026-11-13

### Novedades
- es: Cada instancia de Odoo recicla sus procesos antes de quedarse sin memoria, tiene un tope de CPU y se reinicia sola si deja de responder. PostgreSQL se ajusta a la memoria real del servidor y los despliegues de producción vuelven solos a la versión anterior si Odoo no arranca.
- en: Each Odoo instance recycles its processes before running out of memory, has a CPU ceiling and restarts by itself if it stops answering. PostgreSQL is sized to the server's real memory, and production deployments go back to the previous version by themselves if Odoo does not start.
- pt: Cada instância do Odoo recicla seus processos antes de ficar sem memória, tem um limite de CPU e reinicia sozinha se parar de responder. O PostgreSQL se ajusta à memória real do servidor e as implantações de produção voltam sozinhas à versão anterior se o Odoo não iniciar.
- fr: Chaque instance Odoo recycle ses processus avant de manquer de mémoire, a un plafond de CPU et redémarre d'elle-même si elle cesse de répondre. PostgreSQL s'adapte à la mémoire réelle du serveur et les déploiements de production reviennent d'eux-mêmes à la version précédente si Odoo ne démarre pas.
- it: Ogni istanza di Odoo ricicla i suoi processi prima di esaurire la memoria, ha un tetto di CPU e si riavvia da sola se smette di rispondere. PostgreSQL si adatta alla memoria reale del server e i deploy di produzione tornano da soli alla versione precedente se Odoo non si avvia.
- de: Jede Odoo-Instanz recycelt ihre Prozesse, bevor der Speicher ausgeht, hat eine CPU-Obergrenze und startet von selbst neu, wenn sie nicht mehr antwortet. PostgreSQL richtet sich nach dem tatsächlichen Speicher des Servers, und Produktions-Deployments kehren von selbst zur vorherigen Version zurück, wenn Odoo nicht startet.

### Added
- Core 3.50.1: Odoo's own memory limits and a CPU ceiling per instance, connections that add up, PostgreSQL sized from the machine with slow queries visible, settings of the shared containers applied in the maintenance window, requests per instance from the access log, restarts of what stops answering, pgdog asked for a query, and production deployments that go back by themselves.
- At start the agent makes sure of PostgreSQL's extensions: `pg_stat_statements`, and `unaccent` and `pg_trgm` for new databases.

### Changed
- Nightly backups spread over 50 minutes after 03:00, each environment always at its own minute.
- The installer and the configuration template no longer write PostgreSQL's memory, `max_connections` or pgdog's timings: the agent works them out, and the template's one-hour `server_lifetime`, which cut websockets, is gone.

## [1.136.0] — 2026-11-13

### Novedades
- es: Dooservice ve ahora cuándo una instancia se reinicia en bucle, la mata el sistema por falta de memoria o queda parada, y cuánta CPU y memoria usa cada una.
- en: Dooservice now sees when an instance restarts in a loop, is killed by the system for lack of memory or is left stopped, and how much CPU and memory each one uses.
- pt: O Dooservice agora vê quando uma instância reinicia em loop, é morta pelo sistema por falta de memória ou fica parada, e quanta CPU e memória cada uma usa.
- fr: Dooservice voit désormais quand une instance redémarre en boucle, est tuée par le système faute de mémoire ou reste arrêtée, et combien de CPU et de mémoire chacune utilise.
- it: Dooservice ora vede quando un'istanza si riavvia in loop, viene terminata dal sistema per mancanza di memoria o resta ferma, e quanta CPU e memoria usa ciascuna.
- de: Dooservice erkennt jetzt, wenn eine Instanz in einer Schleife neu startet, vom System wegen Speichermangel beendet wird oder gestoppt bleibt, und wie viel CPU und Speicher jede nutzt.

### Added
- Core 3.49.0: each environment's container state, health, restarts, last OOM kill, memory and CPU on every heartbeat.
- The heartbeat carries `infrastructure`: Postgres, pgdog and Traefik with their health. A failure to read them costs that field, never the heartbeat.

## [1.135.0] — 2026-11-10

### Novedades
- es: Los agentes de IA conectados a Dooservice pueden trabajar en el código del proyecto en un espacio propio y proponer el cambio como PR, sin tocar ningún entorno.
- en: AI agents connected to Dooservice can work on a project's code in a workspace of their own and propose the change as a pull request, without touching any environment.
- pt: Os agentes de IA conectados ao Dooservice podem trabalhar no código do projeto num espaço próprio e propor a mudança como PR, sem tocar em nenhum ambiente.
- fr: Les agents IA connectés à Dooservice peuvent travailler sur le code du projet dans un espace à eux et proposer le changement en pull request, sans toucher aucun environnement.
- it: Gli agenti IA collegati a Dooservice possono lavorare sul codice del progetto in uno spazio proprio e proporre la modifica come pull request, senza toccare alcun ambiente.
- de: Mit Dooservice verbundene KI-Agenten können in einem eigenen Arbeitsbereich am Code des Projekts arbeiten und die Änderung als Pull Request vorschlagen, ohne eine Umgebung zu berühren.

### Added
- Core 3.48.0: `workspace.*`, an AI agent's workspace of a development environment's repository on a branch of its own, published with a pull request. The agent announces `workspaces/1`; it needs gitd 0.15.1, which this platform carries.

## [1.134.1] — 2026-11-10

### Novedades
- es: gitd, el servicio de git de cada servidor, pasa a 0.15.1: espacios de trabajo en ramas propias y publicar de nuevo sin pedir otro PR.
- en: gitd, each server's git service, moves to 0.15.1: workspaces on branches of their own, and publishing again without asking for another pull request.
- pt: O gitd, o serviço de git de cada servidor, passa para 0.15.1: espaços de trabalho em branches próprios e publicar de novo sem pedir outro PR.
- fr: gitd, le service git de chaque serveur, passe en 0.15.1 : des espaces de travail sur leurs propres branches, et republier sans demander une autre pull request.
- it: gitd, il servizio git di ogni server, passa a 0.15.1: spazi di lavoro su branch propri e ripubblicare senza chiedere un'altra pull request.
- de: gitd, der Git-Dienst jedes Servers, wechselt auf 0.15.1: Arbeitsbereiche auf eigenen Branches und erneutes Veröffentlichen ohne weiteren Pull Request.

### Changed
- gitd 0.11.0 → 0.15.1 in `platform.toml`. The contract only grew (`PrepareRequest.new_branch`, `UpdateRequest.merge`, an empty `PublishRequest.branch`, `WorkspaceService.List`, `REASON_CONFLICT`); nothing changes on Linux for what the agent already asks, and `gitd serve` reads the same files.

## [1.134.0] — 2026-11-09

### Novedades
- es: Los agentes de IA conectados a Dooservice pueden consultar los datos de Odoo de un entorno; en producción solo leen.
- en: AI agents connected to Dooservice can query an environment's Odoo data; in production they only read.
- pt: Os agentes de IA conectados ao Dooservice podem consultar os dados do Odoo de um ambiente; em produção só leem.
- fr: Les agents IA connectés à Dooservice peuvent consulter les données Odoo d'un environnement ; en production, ils ne font que lire.
- it: Gli agenti IA collegati a Dooservice possono consultare i dati Odoo di un ambiente; in produzione leggono soltanto.
- de: Mit Dooservice verbundene KI-Agenten können die Odoo-Daten einer Umgebung abfragen; in der Produktion lesen sie nur.

### Added
- Core 3.47.0: `query.odoo`, one ORM operation in an environment's Odoo as its admin user, rolled back unless a call is committed and never committed on production. The agent announces `odoo/query`.

## [1.133.1] — 2026-11-01

### Novedades
- es: Actualizaciones de seguridad de librerías internas.
- en: Security updates of internal libraries.
- pt: Atualizações de segurança de bibliotecas internas.
- fr: Mises à jour de sécurité de bibliothèques internes.
- it: Aggiornamenti di sicurezza delle librerie interne.
- de: Sicherheitsupdates interner Bibliotheken.

### Security
- certifi 2026.10.23 and dnspython 2.9.1 in the binary, past their advisories; filelock, virtualenv and setuptools in the tooling.

## [1.133.0] — 2026-11-01

### Novedades
- es: Mejoras internas de comunicación con la plataforma; no cambia nada en tu servidor.
- en: Internal improvements in how the server talks to the platform; nothing changes on your server.
- pt: Melhorias internas na comunicação com a plataforma; nada muda no seu servidor.
- fr: Améliorations internes de la communication avec la plateforme ; rien ne change sur votre serveur.
- it: Miglioramenti interni nella comunicazione con la piattaforma; sul tuo server non cambia nulla.
- de: Interne Verbesserungen in der Kommunikation mit der Plattform; auf deinem Server ändert sich nichts.

### Changed
- Core 3.46.0: the replies to the orchestrator's queries are typed, with the shared vocabulary of states, and leave out what the orchestrator never read (passwords, container ids, configuration snapshots).

## [1.132.0] — 2026-11-01

### Novedades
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

### Changed
- **Needs core 3.45.0**. A failed job and a refused
  query carry a failure code and its params beside the English detail (`JobFailures.of`); the
  orchestrator and the panel read the detail alone from older agents.

## [1.131.0] — 2026-10-31

### Novedades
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

### Security
- **Core 3.44.0.** The agent makes and keeps its own NATS key: on first start it renews with
  its current identity, signed, sending its new public key, and receives a JWT only; renewal
  is checked every hour.
- It dials the NATS address the orchestrator hands over (kept as `nats.url`, e.g.
  `tls://nats.dooservice.sh:4443`, TLS-first with a verified certificate) for 20 s, then falls
  back to the address in `agent.toml`; it announces `nats/tls` when encrypted.
- Backup and filestore requests are signed with its key.
- An unreadable key is logged instead of stopping the agent.

## [1.130.2] — 2026-10-31

1.130.0 and 1.130.1 were tagged but never published: their release stopped at lint.

### Novedades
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

### Changed
- **Core 3.43.1**: a pull request's words come from dooservice/locales, every language
  complete.
- The binary ships every file of the sdk's `locales` submodule.
- The release notes ask for a line per change and language.

## [1.129.0] — 2026-10-31

### Novedades
- es: La descripción de las pull requests que se publican desde la consola sale en tu
  idioma (español, inglés, portugués, francés, italiano o alemán); el título y el código
  siguen en inglés.
- en: The description of pull requests published from the console is in your language
  (Spanish, English, Portuguese, French, Italian or German); the title and the code stay
  in English.

### Changed
- **Core 3.42.0**: a pull request's description in the publisher's language, from one
  catalog file per language; the console gets `DOOSERVICE_PULL_TEMPLATE`.
- The binary ships `dooservice_sdk/code/locales/*.toml`.

## [1.128.0] — 2026-10-31

### Novedades
- es: Publicar desde la consola abre ahora también las pull requests de los submódulos que
  cambiaron, cada una hacia su rama, enlazadas y diciendo en qué orden fusionarlas. Publicar
  otra vez en la misma sesión actualiza esas mismas pull requests en lugar de abrir otras, y
  cada una dice quién pidió el cambio y qué pruebas se ejecutaron.
- en: Publishing from the console now also opens the pull requests of the submodules that
  changed, each into its own branch, linked and saying in which order to merge them.
  Publishing again in the same session updates those same pull requests instead of opening
  new ones, and each says who asked for the change and which tests were run.

### Changed
- **Core 3.40.0**: gitd abre todas las pull requests de una publicación; una rama por sesión
  de consola; título y descripción obligatorios; evento `published` para el panel.
- **gitd 0.11.0**: pull requests de submódulos, publicar actualizando la rama y su pull request.

## [1.127.0] — 2026-10-28

### Novedades
- es: Cada Odoo tiene ahora su propia contraseña maestra, que nadie conoce, en lugar de la
  que trae Odoo por defecto. Los entornos de desarrollo la toman al momento; los de
  producción, en su siguiente despliegue.
- en: Each Odoo now has its own master password, known to nobody, instead of Odoo's
  default one. Development environments take it at once; production ones at their next
  deploy.

### Security
- **Core 3.39.0**: `admin_passwd` sellado en cada `odoo.conf` en lugar de dejar `admin`.

## [1.126.0] — 2026-10-27

### Novedades
- es: Borrar un proyecto ya no se queda a medias si la base de datos estaba detenida: se
  arranca sola y cada parte se borra aunque otra falle. Además, una copia que todavía se
  está haciendo ya no avisa como si hubiera fallado.
- en: Deleting a project no longer stops halfway when the database was stopped: it starts
  on its own and every part is removed even if another one fails. A backup still running
  no longer warns as if it had failed.

### Changed
- **Core 3.38.0**: borrado de proyectos y entornos por pasos, sin cortarse en un Postgres o pgdog parado.
- El latido informa la última copia terminada.

## [1.125.0] — 2026-10-18

### Novedades
- es: Los respaldos son mucho más rápidos y ocupan mucho menos: cada archivo adjunto se sube
  una sola vez y cada noche solo viajan la base de datos y los archivos nuevos. Restaurar y
  clonar ya no descomprimen todo, y «Descargar» prepara el zip en unos minutos.
- en: Backups are much faster and take far less space: each attachment is uploaded once,
  and each night only the database and the new files travel. Restoring and cloning no
  longer unpack everything, and «Download» prepares the zip in a few minutes.

### Changed
- **Core 3.37.0.**
- Anuncia `backup/export` y lleva dentro los programas que el respaldo corre en el contenedor de Odoo.
- La ronda horaria retira los respaldos de entornos eliminados hace más de un mes.

## [1.124.1] — 2026-10-18

### Novedades
- es: Lo que publica la IA de la consola pasa antes por reglas: no puede tocar `.github`,
  `.gitmodules` ni los repositorios de OCA u Odoo, no puede borrar migraciones ni tests, y
  como mucho cambia 50 archivos. Si incumple una, no se sube nada y te dice cuál.
- en: What the console's AI publishes passes rules first: it cannot touch `.github`,
  `.gitmodules` or the OCA and Odoo repositories, cannot delete migrations or tests, and
  changes at most 50 files. If it breaks one, nothing is pushed and it says which.

### Changed
- **Core 3.36.1.**
- **gitd 0.10.0** (antes 0.5.0). El contrato solo creció; trae las reglas de publicación que usa
  la consola. Sin `gitd-mount`, los workspaces se siguen haciendo como hasta ahora.

## [1.124.0] — 2026-10-17

### Novedades
- es: Si tu Odoo de producción deja de responder (por ejemplo, no puede abrir su base de
  datos), recibirás un correo a los tres minutos, y quien entre verá una página de
  Dooservice que reintenta sola.
- en: If your production Odoo stops responding (for example, it cannot open its database),
  you get an email within three minutes, and visitors see a Dooservice page that keeps
  retrying.

### Changed
- **Core 3.36.0.**

## [1.123.0] — 2026-10-17

### Novedades
- es: Mantenimiento interno del servicio que guarda las copias de tus repositorios; en tu
  servidor todo sigue funcionando igual.
- en: Internal maintenance of the service that keeps the copies of your repositories;
  everything on your server keeps working as before.

### Changed
- **gitd 0.5.0.** gitd ya no trae nada de dooservice: su socket por defecto es
  `/run/gitd/gitd.sock`, así que `agent install` escribe ahora `socket` en
  `/etc/dooservice/gitd.toml`, tomado de `sdk.gitd_socket`. El actualizador lo reescribe
  antes de instalar el gitd nuevo, así que ningún servidor lo busca en otro sitio. El
  release descarga `gitd-linux-amd64` (antes `dooservice-gitd-linux-amd64`) y lo sigue
  publicando como `dooservice-gitd`. gitd lee también de GitLab (con subgrupos),
  Bitbucket, Gitea, Forgejo y servidores propios, también por SSH en otro puerto.
- **docs/gitd.md.** Cómo usa el agente gitd: instalación, rutas, credenciales, consolas,
  publicación y salud, que antes estaba en el diseño de gitd.

## [1.122.1] — 2026-10-17

### Novedades
- es: El recolector nocturno ya no borra las claves de despliegue ni las carpetas que guardas
  junto al proyecto; solo quita entornos que ya no existen.
- en: The nightly collector no longer removes deploy keys or folders kept next to a project;
  it only takes out environments that no longer exist.

### Changed
- **Core 3.35.1.**

## [1.122.0] — 2026-10-17

### Novedades
- es: La Capa de negocio se retira. Cuando cada entorno toma su próxima imagen de Odoo, se
  desinstala el módulo «Dooservice» de su base y se borra lo que la capa había dejado en el
  servidor.
- en: The Business layer is retired. As each environment takes its next Odoo image, the
  "Dooservice" module is uninstalled from its database and whatever the layer left on the
  server is removed.

### Removed
- **Core 3.35.0.** El agente deja de atender los trabajos `business.*`, de anunciar
  `business/1` y de hacer la ronda nocturna de la capa. Se quita el comando `bridge` y lo
  que el binario empaquetaba para el puente, y una importación oculta a un módulo que ya no
  existía (`dooservice_sdk.proxy.traefik`).

## [1.121.2] — 2026-10-16

### Novedades
- es: «Proponer procesos» y las demás tareas con IA aceptan pequeñas variaciones de formato en
  la respuesta del modelo, como un dato suelto donde se esperaba una lista.
- en: "Propose processes" and the other AI tasks accept small format variations in the model's
  answer, such as a single value where a list was expected.

### Changed
- **Core 3.34.2.** Las respuestas del modelo se ajustan a la forma pedida antes de leerlas.

## [1.121.1] — 2026-10-16

### Novedades
- es: «Proponer procesos» ya no falla cuando la IA rellena por su cuenta datos que pone la
  plataforma, como la versión de la ficha.
- en: "Propose processes" no longer fails when the AI fills in on its own what the platform
  sets, such as the form's version.

### Changed
- **Core 3.34.1.** Lo que decide la plataforma en una ficha se descarta de la respuesta del
  modelo antes de leerla.

## [1.121.0] — 2026-10-16

### Novedades
- es: Llega la Capa de negocio: tus consultas, incidencias y cambios se abren como tickets
  desde el propio Odoo, cada proceso de tu empresa tiene su ficha con sus casos de prueba, y
  todo cambio de configuración se ensaya primero en una copia y se aplica a producción solo
  cuando lo apruebas.
- en: The Business layer arrives: your questions, incidents and changes open as tickets from
  Odoo itself, each process of your company has its form with its test cases, and every
  configuration change is rehearsed on a copy first and applied to production only once you
  approve it.

### Changed
- **Core 3.34.0.** El agente atiende los trabajos `business.*` y anuncia `business/1`; la
  ronda nocturna la hace `BusinessNightly` y reinicia los entornos con una configuración
  escrita para la ventana. Dejan de anunciarse `brain/ask`, `assistant/config`,
  `brain/build` y `brain/automate`.

## [1.120.1] — 2026-10-16

### Novedades
- es: La limpieza automática pasa una vez al día, en el horario de mantenimiento de tu
  servidor. «Limpiar ahora» sigue disponible cuando quieras.
- en: Automatic cleaning runs once a day, in your server's maintenance window. “Clean now”
  is still there whenever you want it.

### Changed
- **Core 3.33.1.**

## [1.120.0] — 2026-10-16

### Novedades
- es: Limpieza automática: cada servidor quita solo lo que dejaron los entornos y proyectos
  borrados (contenedores, bases, carpetas, imágenes y certificados). En el panel, en
  Almacenamiento, verás el historial y podrás limpiar al momento. Además, el módulo del
  asistente de Odoo se actualiza solo cuando un entorno recibe una imagen nueva.
- en: Automatic cleaning: each server removes only what deleted environments and projects
  left behind (containers, databases, folders, images and certificates). In the panel,
  under Storage, you see the history and can clean right away. The Odoo assistant's module
  also updates itself when an environment takes a new image.

### Added
- **Core 3.33.0.** Atiende `collector.run` y anuncia `collector/1`.

## [1.119.1] — 2026-10-16

### Novedades
- es: Arreglado: en algunos servidores, al actualizar el proxy todas las direcciones
  respondían «404 page not found» aunque Odoo funcionaba. Un servidor afectado se arregla
  solo en su ventana de mantenimiento.
- en: Fixed: on some servers, updating the proxy made every address answer “404 page not
  found” while Odoo was working. An affected server fixes itself in its maintenance window.

### Fixed
- **Core 3.32.1.** El proxy solo usa la página de estado cuando su fichero está escrito.

## [1.119.0] — 2026-10-15

### Novedades
- es: El asistente de Odoo responde con botones: elige una opción, envía o corrige una
  solicitud, mira un gráfico contado con tus permisos o el diagrama del proceso, y valora
  la respuesta. Nada se crea ni se envía sin pulsar un botón que lo diga.
- en: The Odoo assistant answers with buttons: pick an option, send or correct a request,
  see a chart counted with your own access or the process diagram, and rate the answer.
  Nothing is created or sent without pressing a button that says so.

### Added
- **Core 3.32.0.** Las respuestas del asistente llevan sus piezas (`cards`) y las
  valoraciones se guardan como memoria `feedback`.

## [1.118.1] — 2026-10-15

### Novedades
- es: «Hecho a mano en Odoo» muestra solo lo creado desde las pantallas de Odoo; ya no
  aparecen las tareas programadas de Odoo ni las del asistente.
- en: “Made by hand in Odoo” shows only what was made from Odoo's screens; Odoo's own
  scheduled actions and the assistant's no longer show there.

### Fixed
- **Core 3.31.1.**

## [1.118.0] — 2026-10-15

### Novedades
- es: «Aplicar mantenimiento ahora» en el panel: las piezas compartidas del servidor se
  actualizan cuando quieras, sin esperar el horario. «Abrir instancia» funciona en un
  entorno nuevo desde que se crea, y reinstalar un servidor ya no lo deja reiniciándose.
- en: “Run maintenance now” in the panel: the server's shared pieces update when you want,
  without waiting for the window. “Open instance” works on a new environment as soon as it
  exists, and reinstalling a server no longer leaves it restarting.

### Added
- **Core 3.31.0.** Atiende `platform.apply_shared` y anuncia `platform/apply-shared`; espera
  a su cola de trabajos si una conexión anterior aún la tiene.

## [1.117.0] — 2026-10-15

### Novedades
- es: Páginas de estado: mientras un Odoo se crea, se actualiza, se restaura, arranca, está
  detenido o no existe, quien lo abre ve qué pasa (y cuánto falta) en lugar de un error, y
  entra solo cuando Odoo vuelve a responder. Llegan al proxy de cada servidor en su ventana.
- en: Status pages: while an Odoo is being created, updated, restored or started, is
  stopped, or does not exist, whoever opens it sees what is happening (and how far along)
  instead of an error, and is taken in as soon as Odoo answers. They reach each server's
  proxy in its window.

### Added
- **Core 3.30.0.** El agente arranca el contenedor `dooservice-status` y escribe la ficha
  de cada dirección (`StatusPages`); anuncia `status_pages/1`.

## [1.116.0] — 2026-10-15

### Novedades
- es: «Conectar» en el panel: entra en el Odoo de un entorno ya con tu usuario (el de tu
  mismo correo), sin escribir la contraseña. A producción solo pueden los administradores.
- en: “Connect” in the panel: sign in to an environment's Odoo as your own user (the one
  with your email), without typing a password. Only admins connect to production.

### Added
- **Core 3.29.0.** El agente pide la clave pública de Conectar al orquestador al arrancar y
  cada hora (`ConnectKey`) y la escribe en todos los entornos; anuncia `connect/1`.

## [1.115.1] — 2026-10-15

### Novedades
- es: El panel muestra al momento la imagen de Odoo que usa cada entorno tras «Aplicar
  ahora» o un despliegue, sin esperar a la siguiente revisión horaria.
- en: The panel shows at once the Odoo image each environment runs after “Apply now” or a
  deploy, without waiting for the next hourly check.

### Fixed
- **Core 3.28.1.** El heartbeat vuelve a medir las imágenes de los entornos cada vez
  (`PlatformWatcher.live_state`); si Docker no responde, envía las de la última ronda.

## [1.115.0] — 2026-10-15

### Novedades
- es: Cerebro del proyecto: los procesos describen cómo trabaja tu empresa en Odoo, con sus
  cifras y su configuración (diarios, planes, niveles de seguimiento), y ya no incluyen
  aplicaciones instaladas que no se usan. Pulsa «Redactar de nuevo» para rehacerlos.
- en: Project brain: processes describe how your company works in Odoo, with its own
  figures and setup (journals, plans, follow-up levels), and no longer include installed
  apps nobody uses. Press “Draft again” to rewrite them.

### Changed
- **Core 3.28.0.** Lectura de uso por conteos agrupados y redacción basada en evidencia.

## [1.114.0] — 2026-10-15

### Novedades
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

### Added
- **Core 3.27.0**: trabajos `assistant.configure` y `brain.build`.
- Anuncia `brain/ask` y `assistant/config` siempre, y `brain/build` y `brain/automate` con
  las consolas, que es donde están las imágenes del operador. Core 3.27.0 trae además
  `brain.propose` y `brain.proposal`.

## [1.113.1] — 2026-10-15

### Novedades
- es: Corrige la 1.113.0: el servidor vuelve a avisar de todo lo que sabe hacer, así que
  siguen funcionando las actualizaciones por horario, «Actualizar ahora», las pruebas de
  restauración y los clones desde una copia.
- en: Fixes 1.113.0: the server again announces everything it can do, so scheduled
  updates, “Update now”, restore tests and clones from a backup keep working.

### Fixed
- `HeartbeatSender.capabilities` vuelve a anunciar `BACKUP_HISTORY`, `BACKUP_VERIFY`,
  `BACKUP_ORIGIN`, `CLONE_FROM_BACKUP`, `RESULTS`, `PLATFORM`, `SCHEDULE` y `TAKE_NOW`;
  el paso a `AgentCapability` de la 1.113.0 las había quitado. Prueba nueva en
  `tests/test_heartbeat_capabilities.py`.

## [1.113.0] — 2026-10-15

### Novedades
- es: Cerebro del proyecto: el servidor lee cada noche y después de cada despliegue cómo
  está configurada la producción de cada proyecto, sin leer ningún registro, y lo guarda
  en el propio servidor. Se ve en la pestaña Cerebro del proyecto.
- en: Project brain: every night and after each deploy the server reads how each
  project's production is set up, without reading any record, and keeps it on the server
  itself. It shows in the project's Brain tab.

### Added
- **Core 3.25.0.** Lectura nocturna de los cerebros en la ventana de mantenimiento
  (`BrainNightly`), y los trabajos `brain.*`. El binario incluye `dooservice_sdk.brain`.

### Changed
- Un `constants.py` por paquete; las capacidades que anuncia son `AgentCapability`. Los
  comandos usan `DEFAULT_CONFIG_PATH` y `TEMPLATES_DIR` del paquete en lugar de copias.

## [1.112.0] — 2026-10-14

### Novedades
- es: Mantenimiento interno del agente; nada cambia en su uso ni en el panel.
- en: Internal maintenance of the agent; nothing changes in how it is used or in the panel.

### Changed
- Sin funciones sueltas: los comandos, el demonio, la red, la inscripción y la renovación
  de credenciales viven en clases (`PgCommands`, `AgentDaemon`, `ServerAddress`…), y los
  scripts de release también (`ReleaseSigning`, `RolloutAdvance`). El script de consola es
  `dooservice_agent.cli:AgentCli.main`; los comandos no cambian.

## [1.111.1] — 2026-10-14

### Novedades
- es: La prueba semanal de restauración funciona también en servidores cuya contraseña de
  base de datos no coincidía con su configuración. No hay que hacer nada en el servidor.
- en: The weekly restore test also works on servers whose database password did not match
  their configuration. Nothing needs doing on the server.

### Fixed
- **Core 3.24.1.** Antes de entrar, la prueba de restauración fija la contraseña del
  superusuario a la configurada, por el socket local del contenedor.

## [1.111.0] — 2026-10-14

### Novedades
- es: Al cerrar una consola, el servidor vuelve a conservar el modo de historial de su
  copia de trabajo (completo o solo las puntas) en lugar de perderlo.
- en: When a console closes, the server keeps its working copy's history mode (full or
  tips only) again instead of losing it.

### Fixed
- **Core 3.24.0.** `gitd.history` se descartaba siempre al devolver una consola su copia de
  trabajo.

### Changed
- Core 3.24.0: sin funciones sueltas ni expresiones regulares; `Subjects`,
  `CredentialsFile` y el resto de clases nuevas en lugar de funciones de módulo.
- Acciones de GitHub al día: `checkout` v7, `setup-uv` v10.3.0, `action-gh-release` v3.

## [1.110.0] — 2026-10-14

### Novedades
- es: Cada servidor nuevo tiene su propia contraseña de base de datos, generada al
  instalarlo; ya no existe una contraseña por defecto compartida.
- en: Each new server gets its own database password, generated when it is installed;
  there is no longer a shared default password.

### Security
- **Core 3.23.0.** Sin contraseña de superusuario de PostgreSQL conocida: si la
  configuración no trae una, el servidor genera una aleatoria y la guarda en
  `{data_dir}/secrets/postgres-superuser` (0600). La plantilla `agent.toml` que el agente
  copia cuando no hay configuración ya no trae `change_me`.

### Changed
- El latido mide el servidor con `ServerMetrics` (`daemon/metrics.py`) en vez de una tupla
  de nueve valores; la ronda de copias recibe su mantenimiento por un protocolo.
- **Cero avisos de lint, tipos y formato** en `src`, `tests` y `scripts`, sin silenciar
  nada; tipos propios para `nkeys`. `make check` ejecuta lint, formato, tipos y tests, y
  el CI de cada push y el del release ejecutan exactamente eso.

## [1.109.0] — 2026-10-13

### Novedades
- es: La prueba semanal de restauración de copias ya no marca como fallidas copias que se
  restauran bien. Si una falla de verdad, la alerta dice qué error tuvo.
- en: The weekly backup restore test no longer marks as failed backups that restore
  fine. When one really fails, the alert says which error it had.

### Fixed
- Core 3.22.2: la prueba de restauración no cuenta el `SET transaction_timeout` que escribe
  el `pg_dump` 18 de las imágenes de Odoo y que PostgreSQL 16 no conoce.

## [1.108.0] — 2026-10-13

### Novedades
- es: Actualizar los submódulos de un proyecto ya no falla la primera vez con «could not
  read … with the key at …». Antes había que pulsar de nuevo para que funcionara.
- en: Updating a project's submodules no longer fails the first time with «could not read
  … with the key at …». Before, it took a second click to go through.

### Fixed
- **gitd 0.4.1.** Al actualizar un entorno, el `git fetch` desde el pool del repositorio
  intentaba traer también los submódulos cuyo commit fijado cambiaba (`on-demand`, lo que
  git hace por defecto), y sus pools aún no tenían ese commit: gitd los trae justo después.
  El fetch fallaba con «Errors during submodule fetch» y el segundo intento pasaba porque
  las ramas ya se habían movido. Ahora no entra en los submódulos.
- **Core 3.22.1.** Un fallo que no es de acceso dice el repositorio y lo que git dijo, en
  lugar de culpar a la clave del proyecto.

### Changed
- Core 3.22.0. Al firmar una plataforma, `scripts/release_rings.py` ya no escribe
  `internal_servers` en el manifiesto, y el anillo `internal` ya no existe: el primero es
  `canary`.

## [1.107.0] — 2026-10-13

### Novedades
- es: Las versiones de Odoo que ofrece el panel salen de la plataforma publicada: una
  versión nueva aparece en cuanto la plataforma trae su imagen, sin actualizar el panel.
  Un proyecto ya no se crea con una versión supuesta si no se indica ninguna.
- en: The Odoo versions the panel offers come from the published platform: a new version
  shows up as soon as the platform carries its image, with no panel update. A project is
  no longer created on an assumed version when none is given.

### Changed
- Core 3.21.0.
- `platform.toml` tiene `[preview] odoo`, las versiones que Odoo aún no lanzó; firmar la
  plataforma se niega si una no tiene imagen.

## [1.106.0] — 2026-10-13

### Novedades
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

### Changed
- `PlatformWatcher.first_platform`: sin plataforma y sin entornos, la ronda se da por
  alcanzada y dentro de la ventana.
- `install.sh`: `detect_region` deja vacías `UTC` y las zonas `Etc/*`.

## [1.105.0] — 2026-10-12

### Novedades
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

### Added
- Core 3.20.0. Anuncia `console/production/1`.

## [1.104.0] — 2026-10-11

### Novedades
- es: Clonación de un entorno a partir de una de sus copias de seguridad completas, además de
  su estado actual.
- en: An environment can be cloned from one of its full backups, as well as from its
  current state.

### Added
- Core 3.18.0. Anuncia `clone/from-backup`.

### Removed
- El aviso por `[updates]` en `agent.toml`: los horarios se ponen desde el panel desde 1.97.0.

## [1.103.1] — 2026-10-11

### Novedades
- es: La prueba de restauración semanal ya funciona; antes fallaba en todos los
  servidores sin llegar a restaurar la copia.
- en: The weekly restore test now works; it used to fail on every server before the
  backup was restored.

### Fixed
- Core 3.16.1: la prueba entra como el superusuario de la plataforma.

## [1.103.0] — 2026-10-10

### Novedades
- es: La lista de copias de seguridad indica dónde está cada copia y por qué se
  conserva, y una restauración puede tomar la copia del servidor, de la ubicación
  principal o de la inmutable.
- en: The backup list shows where each copy is and why it is kept, and a restore can
  take the copy from the server, the primary location or the immutable one.

### Added
- Core 3.16.0. Anuncia `backup/origin`.

## [1.102.1] — 2026-10-10

### Novedades
- es: Corrige la actualización a 1.102.0, que se deshacía en los servidores con
  respaldos guardados. Trae todo lo de 1.102.0.
- en: Fixes the update to 1.102.0, which was rolled back on servers that had backups
  stored. Brings everything in 1.102.0.

### Fixed
- Core 3.15.1: la migración de la huella de los backups arranca sobre una base con
  backups.

## [1.102.0] — 2026-10-10

### Novedades
- es: Los respaldos se cuidan solos cada hora: las copias que no subieron se reintentan,
  los predeploy caducan a las 24 horas (6 en desarrollo) y una copia sospechosamente
  pequeña ya no desplaza a las buenas.
- en: Backups now look after themselves every hour: uploads that failed are retried,
  pre-deploy backups expire after 24 hours (6 in development) and a suspiciously small
  backup no longer pushes out the good ones.

### Added
- **Ronda de respaldos cada hora** (`daemon/backup_round.py`) para todos los entornos
  activos, de producción y de desarrollo: reintenta las subidas del último día, aplica la
  retención y libera disco si hace falta. Un paso que falla no detiene los demás.
- Anuncia `backup/verify`: el orquestador puede pedirle una restauración de prueba.
- Core 3.15.0.

## [1.101.1] — 2026-10-10

### Novedades
- es: Los pull requests que publica la consola siguen una estructura fija en tu idioma
  (título y secciones) y se firman como Dooservice; los commits de la IA llevan a
  Dooservice como coautor.
- en: Pull requests published from the console follow a fixed structure in your language
  (title and sections) and are signed by Dooservice; commits made by the AI are
  co-authored by Dooservice.

### Changed
- **`dooservice publish` comprueba el pull request antes de empujar** (core 3.14.2): título
  `[TAG] modulo: resumen` y las secciones `Resumen`, `Motivo`, `Cambios`, `Cómo probar`,
  `Despliegue`, `Riesgos` y `Referencias` en el idioma de quien publica; si no se
  cumplen, no publica y dice qué falta. Cada pull request termina con «🤖 Generado con
  Dooservice». El coautor lo pone la imagen de la consola del 10 oct 2026.
- Core 3.14.2.

## [1.101.0] — 2026-10-10

### Novedades
- es: Se corrige la actualización de PostgreSQL dentro de su misma versión, que no se
  completaba con las imágenes publicadas a partir del 9 de octubre.
- en: Fixed PostgreSQL updates within the same version, which did not complete with the
  images published from October 9.

### Fixed
- **PostgreSQL se actualiza dentro de su mayor** (core 3.14.1). Con las etiquetas fechadas
  (`16-20261009-3`), el agente creía que la imagen nueva era de otra mayor y se negaba a
  cambiarla: «that needs a guided migration», sin tocar el contenedor. Como el paso quedaba
  fallido para esa plataforma, tampoco migraba los entornos. Esta versión firma una
  plataforma nueva, que vuelve a intentarlo.
- Core 3.14.1.

## [1.100.0] — 2026-10-10

### Novedades
- es: Las operaciones de mantenimiento comienzan al abrirse la ventana configurada, en lugar
  de hacerlo dentro de la hora siguiente.
- en: Maintenance operations now start when the configured window opens, instead of within
  the following hour.

### Changed
- **La ronda de plataforma corre también al abrirse la ventana de mantenimiento.** Antes
  corría cada hora desde que arrancó el agente, y una ventana que abría entre dos rondas
  esperaba hasta una hora: el panel decía 19:01 y el cambio llegaba a las 19:4x. Ahora espera
  lo que llegue antes, la hora o la apertura de la ventana más 30 s, leída en la zona del
  servidor (`daemon/next_round.py`).

## [1.99.0] — 2026-10-09

### Novedades
- es: «Actualizar ahora» instala el agente y la plataforma publicada sin esperar a la etapa
  del servidor. Las operaciones que interrumpen el servicio se realizan en la ventana de
  mantenimiento.
- en: “Update now” installs the agent and the published platform without waiting for the
  server's stage. Operations that interrupt service run in the maintenance window.

### Changed
- **«Actualizar ahora» trae también la plataforma.** El agente apunta la plataforma publicada
  en `update/requested-platform` (core 3.13.0) y su ronda la toma al momento, aunque su anillo
  no haya llegado: descarga y adopta las imágenes enseguida. PostgreSQL, PgDog y Traefik
  esperan a la ventana de mantenimiento, que para esa plataforma rige aunque las
  actualizaciones automáticas estén apagadas; los entornos, a su próximo despliegue. Solo esa
  plataforma: la siguiente vuelve a ir por anillos. Capacidad `platform-now/1`.
- El estado de la plataforma del latido se arma en `daemon/heartbeat_platform.py`.
- Core 3.13.0.

## [1.98.0] — 2026-10-09

### Novedades
- es: Mayor estabilidad de los entornos de desarrollo: se elimina un bloqueo que podía
  dejarlos sin respuesta ante muchas solicitudes simultáneas.
- en: Improved stability of development environments: a bottleneck that could leave them
  unresponsive under many simultaneous requests has been removed.

### Fixed
- **Al arrancar, el agente reescribe el `odoo.conf` de cada entorno que haya cambiado** (core
  3.12.0, sin `dbfilter`) y reinicia en el momento los de desarrollo. Con el filtro, Odoo
  listaba las bases en cada petición sin sesión, agotaba las tres conexiones a `postgres`
  que da PgDog y un entorno sin workers se congelaba 15 s cada vez. Los de producción toman
  el fichero nuevo en su próximo despliegue o renovación de imagen.
- Core 3.12.0.

## [1.97.0] — 2026-10-09

### Novedades
- es: Configuración de los horarios de actualización de cada servidor desde el panel, en su
  propia zona horaria, con una ventana de mantenimiento y una ventana opcional para el
  agente.
- en: Each server's update schedule can be configured from the panel, in its own time zone,
  with a maintenance window and an optional window for the agent.
- es: Las actualizaciones del agente se aplican en cuanto no hay tareas en curso, sin
  interrupción del servicio.
- en: Agent updates are applied as soon as no tasks are running, with no service
  interruption.

### Changed
- **Los horarios de actualización se ponen desde el panel, no en `agent.toml`.** El agente
  guarda los que le manda el orquestador en `update/schedule.json` y los usan él y el
  actualizador: zona horaria, actualizaciones automáticas, ventana de mantenimiento y ventana
  del agente. Hasta recibirlos usa los valores por defecto: zona del sistema, automáticas,
  mantenimiento de 02:00 a 05:00 y sin ventana de agente. `[updates]` de `agent.toml` ya no
  se lee y, si sigue ahí, se avisa en el log; la plantilla ya no lo trae.
- **El agente se actualiza a cualquier hora en que no tenga trabajos**, salvo que tenga una
  ventana propia: reiniciarlo no corta ningún contenedor. Lo que sí corta servicio
  (PostgreSQL, PgDog, Traefik y recrear entornos) sigue esperando a la ventana de
  mantenimiento, ahora en la zona horaria del servidor y con su horario de verano.
- El latido lleva el horario aplicado y la zona del sistema, y anuncia la capacidad
  `schedule/1`.
- **Novedades para el cliente, firmadas en el manifiesto.** Cada versión de este CHANGELOG
  lleva una sección `### Novedades` con líneas `- es:` y `- en:`, y cada build de las
  imágenes la suya en `docker-images/CHANGELOG.md`. `make bump` no etiqueta una versión sin
  ellas y el workflow `platform` no firma un build sin ellas (`scripts/release_notes.py`). El
  manifiesto conserva las anteriores; el panel muestra a cada servidor las que le llegan.
- Las horas mínimas de cada anillo vienen del core (`Ring.minimum_hours`), el mismo dato con
  el que el orquestador estima cuándo llega cada etapa.
- Core 3.11.0.

## [1.96.0] — 2026-10-09

### Changed
- **El actualizador no reinicia el agente en mitad de un trabajo.** El agente escribe en
  `update/busy.json` lo que está haciendo (trabajos, copias programadas, una ronda de la
  plataforma) cada vez que cambia y con cada latido. El actualizador, con todo ya
  descargado, espera hasta 20 minutos a que esté libre. Si no lo está, aplaza: la
  actualización pedida desde el panel se vuelve a intentar en cuanto acaba esa ejecución y la
  de la ventana, en la siguiente vuelta del temporizador. Un informe con más de 3 minutos se
  da por un agente parado. `TimeoutStartSec` del servicio del actualizador pasa a 2400 s.
  Rige desde la actualización siguiente a esta: la que instala 1.96.0 la hace todavía el
  actualizador anterior.
- **Al arrancar, el agente resuelve los trabajos que un reinicio dejó cortados** (core
  3.10.0): deshace lo que creaba una clonación o un aprovisionamiento y los informa como
  fallidos, en lugar de que sigan «en curso».
- El latido lleva los ids de los trabajos en marcha (`running_jobs`), con los que el
  orquestador cierra los que un agente antiguo dejó sin informar.
- Un aprovisionamiento o una clonación que fallan se deshacen enteros: también el volumen,
  la carpeta y la copia temporal.
- Core 3.10.0.

## [1.95.0] — 2026-10-09

Necesita core 3.9.0.

### Added
- **La consola abre la IA en modo código o funcional**, según lo que se eligió en el panel.
  En modo funcional el repositorio se monta en solo lectura y la IA solo configura.

## [1.94.1] — 2026-10-10

### Fixed
- **El latido no llevaba la plataforma adoptada ni las revisiones.** Al añadirle el agente y
  gitd, el estado de la vuelta se copiaba campo por campo y los nuevos se quedaban fuera, así
  que el panel no podía mostrar `Odoo 18.0 · rev. …` en cada entorno. Ahora se parte del estado
  completo y solo se cambia lo que el agente añade.

## [1.94.0] — 2026-10-10

Necesita core 3.8.0.

### Added
- **`dooservice-agent images`** lista las imágenes de la plataforma en el servidor y su estado
  —fijada, anterior, en uso o sobrante— e **`images clean`** borra lo sobrante sin tocar lo
  demás. En lugar de `docker prune`, que borra lo que el agente acaba de descargar.
- **`make rollback PLATFORM=…`** vuelve a las imágenes de una plataforma anterior, en el anillo
  al que había llegado la actual. Cada plataforma publicada se guarda firmada en
  `agent/platforms/<plataforma>.json` para eso. El agente no vuelve atrás: se arregla hacia
  delante.
- El resumen de cada ejecución que firma una plataforma dice qué trae, imagen por imagen.
- `docs/imagenes.md`: las revisiones, construir, fijar, el ciclo de vida en el servidor, volver
  atrás y lo que no hay que hacer.

### Changed
- **Una release del agente ya no cambia imágenes**: lleva las de la plataforma publicada. Solo
  `make platform` fija imágenes nuevas, así que un arreglo del agente nunca trae un Odoo nuevo.
- La firma entiende las revisiones por fecha de `docker-images` (`18.0-20261010`,
  `18.0-20261010-2`) además de las de fecha y hora.

## [1.93.0] — 2026-10-09

Necesita core 3.7.0 y trae gitd 0.4.0.

### Changed
- `repo.branches` devuelve el commit de cada rama, para declarar como submódulo un
  repositorio que GitHub no enseña a la app (fork de Odoo Enterprise).

## [1.92.0] — 2026-10-09

Necesita core 3.6.0.

### Added
- `repo.branches`: lista las ramas de un repositorio desde el servidor con la deploy key que
  usaría un checkout, para los que GitHub no enseña a la app (fork de Odoo Enterprise).

## [1.91.0] — 2026-10-09

Necesita core 3.5.0 y trae gitd 0.3.0.

### Added
- Liberar espacio desde el panel: quita las copias de repositorios que ningún entorno del
  servidor usa y que llevan sin usarse 15 o 30 días. Las que un entorno usa no se tocan.

## [1.90.0] — 2026-10-09

Necesita core 3.4.0.

### Fixed
- Las imágenes de la plataforma se bajan por su nombre con fecha y se comprueba su digest,
  así que en el servidor salen una sola vez y no también como `repositorio@sha256:…`. Las que
  una versión anterior ya bajó por digest siguen saliendo duplicadas hasta que se borran.

### Removed
- `extra-addons`: los entornos ya no lo crean ni lo montan, y Odoo solo carga el
  repositorio del proyecto con sus submódulos. Lo que hubiera en ese directorio se queda en
  disco y deja de cargarse cuando se reescribe el `odoo.conf` del entorno.

## [1.89.1] — 2026-10-09

Necesita core 3.3.1.

### Changed
- Al firmar una plataforma, cada imagen nuestra lleva el nombre con el que la verán los
  servidores: la etiqueta fechada de su build con el mismo digest (`18.0-20261015-1210`), o
  su versión y la fecha de la plataforma si no la tiene. Una imagen que no cambia conserva su
  nombre en las plataformas siguientes.
- `docs/actualizaciones.md` explica cómo se llaman y se limpian las imágenes en un servidor.

## [1.89.0] — 2026-10-09

Cada repositorio se lee con la credencial que decide la plataforma, y todo el git del
servidor pasa por gitd. Necesita core 3.3.0 y trae gitd 0.2.0.

### Changed
- gitd 0.2.0: lee cada repositorio con la credencial que se le manda, sin probar otras.
- El token de la cuenta conectada solo se usa para los repositorios privados donde se
  colabora; los públicos y los propios se leen con su clave.
- `dooservice-agent git check` pregunta a gitd con las claves del proyecto.

### Removed
- El git local sin gitd y los repositorios añadidos junto al código.

## [1.88.0] — 2026-10-09

El servidor entero se actualiza con versión, por anillos y con vuelta atrás por pieza.
Necesita core 3.2.0.

### Added
- **Actualizador por pasos**: comprueba que hay espacio, descarga el agente y gitd antes de
  tocar nada, instala el agente, espera a que reporte sano, instala gitd y comprueba que
  responde en su socket; si no, vuelve al gitd anterior. Deja su estado en
  `/var/lib/dooservice-updater/state.json`.
- **Plataforma**: cada hora el agente lee el manifiesto firmado y lleva las imágenes y los
  contenedores compartidos a lo que fija, sin cortar nada fuera de la ventana salvo que la
  plataforma sea urgente. El latido dice dónde está.
- **Anillos**: `internal` y `canary` por nombre (`AGENT_INTERNAL`, `AGENT_CANARY`), `early`
  para los servidores cuyo dueño lo pidió, `all` para el resto. `make platform` firma una
  plataforma nueva con las imágenes de `platform.toml`; `make promote RING=…` y `make halt`
  la mueven o la paran; el workflow horario `rollout` la lleva al siguiente anillo cuando ha
  pasado su tiempo y el orquestador dice que los servidores alcanzados están bien, y la
  para si no.
- **Prueba de actualización en el CI**: antes de publicar nada, el agente que corren hoy
  los servidores se instala en el runner y se actualiza a la versión nueva con su propio
  actualizador; falla si falta una unidad, si gitd no responde o si el agente no reporta.
- Migraciones de la base del agente al arrancar (core 3.2.0).

### Changed
- `make promote` ya no lleva `VERSION` ni `PERCENT` por defecto: mueve la plataforma
  publicada a un anillo (`RING=`), con `PERCENT` solo para `all`.

## [1.87.2] — 2026-10-09

### Fixed
- **Una actualización buena terminaba con un error de zlib.** El actualizador escribía su
  último mensaje con la consola de `rich`, que carga un módulo nuevo; para entonces el
  proceso ya había sustituido su propio ejecutable, y PyInstaller lee los módulos que
  faltan de ese archivo, que ya es el nuevo. La instalación estaba hecha; solo fallaba el
  mensaje. Ahora sale por `logging`, ya cargado. Se nota a partir de la actualización que
  haga esta versión.

## [1.87.1] — 2026-10-09

### Fixed
- **gitd quedaba instalado sin su servicio** en un servidor cuyo agente llegó a 1.87.0 sin
  pasar por `agent install` (con `update.sh`, por ejemplo): el binario estaba, la unidad
  de systemd no, y el actualizador decía que gitd estaba instalado. Ahora escribe las
  unidades antes de activarlo, y si `agent install` o `systemctl` fallan, el log dice lo
  que contestaron en lugar de darlo por hecho.

## [1.87.0] — 2026-10-09

### Added
- **gitd viaja con el agente.** El release publica la versión de `GITD_VERSION` junto al
  agente y la firma en el mismo manifiesto; el actualizador la instala cuando su hash
  cambia y reinicia `dooservice-gitd`. `agent install` escribe su unidad y
  `/etc/dooservice/gitd.toml` desde el directorio de datos del agente. Si gitd no se
  instala o no responde, el agente sigue haciendo git por su cuenta.
- El git de los entornos pasa por gitd cuando responde (core 3.1.0): un pool por
  repositorio, entornos que ocupan solo su código, forks y Enterprise leídos con el token
  sin claves, y los clones de antes adoptados la primera vez que se tocan.
- **Publicar desde la consola** (`dooservice publish`) y desde el panel: ramas nuevas y
  pull requests en el proyecto y en los submódulos que cambiaron.
- Las conversaciones de IA de la consola se guardan por persona y entorno, y se retoman.
- El latido informa si gitd está instalado, qué versión responde y lo que ocupan sus pools.
- El instalador lanza el actualizador al terminar, para que gitd llegue sin esperar una hora.

### Changed
- Core 3.1.0.

## [1.86.0] — 2026-10-08

### Changed
- **El binario pasa de 45,7 MB a 29,9 MB.** Incluía `boto3`, `botocore` y `structlog`
  sin usarlos: las copias se suben por URLs que firma el orquestador, así que el
  servidor nunca necesita un cliente de almacenamiento.
- **Las claves de los submódulos se buscan solo por el repositorio que abren.** Las
  generadas antes del core 2.5.0 se guardaban con el hash de la dirección y ya no se
  encuentran: un servidor que las tenga debe renombrarlas antes de recibir esta versión
  (en dooservice-agent-1 ya se hizo).

### Fixed
- Clonar solo acepta direcciones que nombran un repositorio: `ext::` y `file://` se
  rechazan antes de llegar a git.
- Arrancar, parar o restaurar un entorno que no tiene contenedor dice eso, en vez de
  fallar en Docker con un error sin sentido.
- Crear o clonar un entorno con repositorio pero sin el nombre del repositorio dice eso,
  en vez de intentar clonar `git@github.com:None.git`.

## [1.85.1] — 2026-10-05

### Fixed
- `update.sh` en un agente anterior a 1.85.0 intentaba delegar en un actualizador que ese
  agente no tiene ("Unknown command update"): la CLI responde bien a `--help` aunque el
  comando no exista. Ahora decide por el número de versión.

## [1.85.0] — 2026-10-05

### Added
- **El agente se actualiza solo.** Un temporizador de systemd (`dooservice-agent-update.timer`)
  comprueba cada hora el manifiesto de releases firmado e instala la versión nueva dentro de
  la ventana de mantenimiento del servidor (por defecto de 2 a 5, hora local; `[updates]`
  en `agent.toml`). Una versión urgente no espera a la ventana y una por debajo de la mínima
  se instala aunque `automatic = false`.
- **Solo instala lo que firma la plataforma.** El manifiesto va firmado con ed25519 y el
  binario se comprueba con el hash que lleva; quien controle el servidor de descargas no
  puede colar otro binario.
- **Vuelta atrás automática.** Tras reiniciar, el actualizador espera a que el agente
  informe que está sano en la versión nueva; si en 3 minutos no lo hace, vuelve a poner el
  binario anterior y no reintenta esa versión por su cuenta.
- **"Actualizar ahora" desde el panel** (`agent.update`): el agente deja una petición que
  un `.path` de systemd convierte en una ejecución del actualizador como root.
- Despliegue por fases: los servidores canario reciben la versión al etiquetarla y
  `make promote VERSION=… PERCENT=…` la lleva al resto; `URGENT=true` y `MIN=…` para una
  actualización de seguridad.
- El latido informa la versión del agente y la versión de la que tuvo que volver atrás.
- `update.sh` delega en el actualizador del agente cuando ya lo tiene.
- El release pasa los tests antes de construir.

## [1.84.0] — 2026-10-05

### Security
- **Ningún nombre puede sacar un borrado de su carpeta** (core 2.8.0): borrar un proyecto o
  un entorno se niega si la ruta no queda dentro de la carpeta de proyectos, y los proyectos
  nuevos solo admiten nombres en minúsculas, dígitos y guiones.

## [1.83.0] — 2026-10-05

### Fixed
- **Restaurar y hacer rollback ya no destruyen producción** (core 2.7.0): se valida la copia
  antes de parar nada, se hace una copia completa del entorno antes de cargar y una copia de
  solo base de datos conserva los adjuntos. El rollback se niega si falta la copia de su
  revisión, y reconstruir producción hace una copia antes.

### Security
- **La renovación de credenciales demuestra tener la seed**: firma el instante con la clave
  que nunca sale del servidor, además de enviar el JWT.
- **Los resultados llevan el id del agente** en el subject (core 2.7.0).
- **El instalador y `update.sh` comprueban el hash del binario** antes de ejecutarlo; la
  release publica `dooservice-agent.sha256` junto al binario.
- **El nombre del servidor se normaliza**: minúsculas, letras, dígitos y guiones, como una
  etiqueta DNS. Un hostname con puntos dejaba al servidor sin aparecer en línea.

## [1.82.1] — 2026-10-04

### Changed
- **La purga deja dos copias por entorno** (core 2.6.1): la última y la última
  pre-despliegue. Antes conservaba todas las pre-despliegue que señalaba un despliegue.

## [1.82.0] — 2026-10-04

### Fixed
- **Las copias grandes suben** (core 2.6.0). La subida se tiraba entera en cuanto una sola
  de sus partes de 50 MB fallaba, así que las copias de varios gigas casi nunca llegaban al
  bucket y se quedaban en el disco del servidor como su única copia. Cada parte se reintenta
  ahora hasta cuatro veces, y una subida que se abandona se aborta en vez de dejar sus
  partes ocupando el bucket.

### Added
- **Purga puntual de copias.** El trabajo de retención acepta `latest_only` —dejar cada
  entorno con su copia más reciente, conservando las que señala un despliegue— y
  `forget_history` —borrar los registros de copias que ya no tienen archivo—. El agente lo
  anuncia en el latido como `retention/purge`.

## [1.81.3] — 2026-10-02

### Fixed
- **«Esperando clave» en submódulos con su clave ya autorizada** (core 2.5.3). La sonda
  buscaba la clave del repositorio solo con el nombre nuevo, y las de los servidores en
  marcha están escritas con el anterior: no las encontraba, probaba únicamente la del
  proyecto —que en GitHub solo abre el repositorio principal, porque una clave de
  despliegue es de un repositorio— y contestaba que hace falta credencial.
- `dooservice-agent repo probe` llamaba a un método que ya no existe.

### Notes
- Las claves se generan y se instalan como `dooservice-<proyecto>-deploy`, la del
  proyecto y la de cada repositorio. Las emitidas antes de ese cambio llevan
  `dooservice-submodule` escrito dentro; es solo la etiqueta y siguen funcionando, así
  que no hay que regenerar ni reautorizar nada en GitHub.

## [1.81.2] — 2026-10-02

### Fixed
- **Comprobar el acceso a un repositorio fallaba en todos** (core 2.5.2). Cada sonda
  contestaba `'function' object has no attribute 'probe'`, así que la pantalla de addons
  dejaba todos los repositorios en «sin comprobar» —incluidos los que ya estaban
  comprobados y funcionando— y volver a darle a «Comprobar claves» no arreglaba nada
  porque el fallo estaba en el agente. Lo rompí en 1.81.0. Lo mismo en
  `dooservice-agent repo probe`.

## [1.81.1] — 2026-10-02

### Fixed
- **El `git.pull` se caía antes de hacer nada** (core 2.5.1). `AttributeError` sobre
  `pending_submodules`, con el submódulo ya sincronizado y la copia de seguridad ya
  hecha, así que el despliegue no llegaba a ocurrir. Lo rompí en 1.81.0 al renombrar ese
  campo. **Todo servidor en 1.81.0 tiene que actualizar a esta.**

## [1.81.0] — 2026-09-27

### Fixed
- **Los submódulos vuelven a traerse con git** (core 2.5.0). `--depth 1` en un submódulo
  significa el commit que fija el superproyecto, y libgit2 lo leía como la punta de una
  rama: un commit fijado que no fuera la punta volvía como `object not found`. Estaba así
  desde 1.74.0.
- **La clave de despliegue se encuentra escriba el cliente la dirección como la escriba.**
  Se guardaba bajo el hash del texto de la URL, así que una clave generada para la forma
  SSH era invisible para un checkout que leía la forma HTTPS en el `.gitmodules`: el
  submódulo salía «esperando clave» con la clave ya pegada en GitHub. Las claves ya
  escritas se siguen leyendo: no hay nada que remigrar en los servidores.

### Requires
- **`git` instalado en el servidor**, como antes de 1.74.0. Es lo que trae los submódulos
  bien, y se ejecuta con hooks, fsmonitor y los transportes `file://` y `ext::` apagados
  desde la línea de órdenes.

## [1.80.0] — 2026-09-26

### Removed
- **Las sesiones de configuración** (core 2.4.0). El agente ya no atiende `session.read`,
  `session.plan` ni `session.propose`: la funcionalidad se retira entera.

## [1.79.1] — 2026-09-26

### Fixed
- **Las sesiones de configuración no llegaban a abrir el puente** (core 2.3.1). Leer el
  entorno y preparar el plan fallaban los dos con «type object 'EnvironmentRepository'
  has no attribute 'get_by_id'». Actualizar el agente a esta versión es lo que lo
  arregla en el servidor.

## [1.79.0] — 2026-09-26

### Changed
- **La clave del modelo ya no se pone en el `agent.toml`** (core 2.3.0). El bloque
  `[sdk.ai]` desaparece: la cuenta la configura cada organización desde la plataforma y
  viaja con el trabajo. Si la tenías puesta en un servidor, quítala: ya no se lee.

## [1.78.0] — 2026-09-26

### Added
- **El agente atiende las sesiones de configuración** (core 2.2.0): lee el entorno,
  propone el plan y convierte una petición en acciones. Nada de eso escribe en Odoo.
- Hace falta poner la clave del proveedor en el `agent.toml` del servidor:

      [sdk.ai]
      api_key = "…"
      model   = "claude-sonnet-5"

  Sin ella el servidor contesta que no puede, en vez de abrir una sesión que no piensa.

## [1.77.0] — 2026-09-26

### Removed
- **El agente deja de levantar casos de IA** (core 2.0.0). Con ellos se van los trabajos
  de pases, fotografías de configuración y guiones de prueba. Lo que dejaron en disco se
  sigue borrando al arrancar, como desde 1.72.0.

El puente sobre `odoo shell` se conserva: es lo que usará la sesión de configuración que
viene.

## [1.76.0] — 2026-09-23

### Fixed
- **Las conexiones del bus de websockets y del cron dejan de reciclarse cada hora**
  (core 1.62.0), los pools de un servidor entero caben en su PostgreSQL, y el proxy deja
  de cortar los websockets a los cinco minutos. Un entorno creado o reconstruido desde
  esta versión escribe además su `max_cron_threads`, sus tiempos de websocket y el
  `db_maxconn` que le corresponde.

## [1.75.0] — 2026-09-22

### Fixed
- **Lo que 1.73.0 y 1.74.0 decían traer, esta vez dentro del binario.** Las dos se
  etiquetaron con el código sin commitear, así que se publicaron con el número nuevo y el
  programa de 1.72.0: ni repaso de montajes al arrancar, ni `env remount`. `make bump`
  ahora se niega a etiquetar si queda algo sin commitear, que es lo único que distinguía
  una release de verdad de una vacía.

## [1.74.0] — 2026-09-22

### Added
- **`dooservice-agent env remount`**: el mismo repaso de montajes que hace el agente al
  arrancar, lanzado a mano y con una tabla de qué se hizo con cada entorno. El de arranque
  ocurre donde nadie mira; este contesta.

### Fixed
- **El repaso de arranque ahora deja rastro siempre** (core 1.61.0), y encuentra el
  contenedor por su nombre cuando el identificador guardado ya no existe.

## [1.73.0] — 2026-09-22

### Fixed
- **Al arrancar, el agente rehace los contenedores que no montan los addons** (core
  1.60.0). Los entornos creados antes de que los addons se repartieran en `/mnt/addons` y
  `/mnt/extra-addons` no cargaban ninguno de los dos por mucho que el código estuviera en
  el servidor: un contenedor conserva los montajes con los que nació. Se reescribe su
  `odoo.conf`, se reapunta `addons_path` y se vuelve a crear el contenedor. No se borra
  ningún directorio, los datos están en un volumen nombrado que sobrevive, y un entorno
  parado se queda parado. Corre en segundo plano, así que el servidor contesta al
  orquestador mientras tanto.

## [1.72.0] — 2026-09-21

### Fixed
- **Cuando clonar o traer el código falla, el error dice contra qué repositorio y con qué
  clave se intentó** (core 1.59.0). Antes solo llegaba lo que contesta el otro extremo,
  que no menciona ninguna de las dos cosas.

## [1.71.0] — 2026-09-21

### Fixed
- **Clonar o reconstruir un entorno sin la clave del proyecto dice qué falta**, en vez del
  `remote rejected authentication: Failed getting response` que contesta el otro extremo
  cuando se le ofrece una clave que no está en disco (core 1.58.1).

## [1.70.0] — 2026-09-21

### Fixed
- **El volcado de la copia previa deja de morir esperando una conexión.** Un Odoo pedía
  más conexiones de las que el pooler reparte y se quedaba con el pool entero; ahora se
  ajusta a lo que hay y deja sitio para volcar, restaurar y crear bases (core 1.57.0).

### Added
- **Traer un repositorio suelto**: lo que se acaba de añadir, o lo que pide el botón de su
  fila, sin revisar los demás.

## [1.69.0] — 2026-09-21

### Fixed
- **Los backups y las restauraciones dejan de quedarse sin conexión.** Hablaban con
  PostgreSQL por la puerta de atrás mientras el entorno lo hace por el pooler, y en un
  servidor con `max_connections` ajustado eso acaba en "remaining connection slots are
  reserved for roles with the SUPERUSER attribute" (core 1.56.0).

## [1.68.0] — 2026-09-21

### Removed
- **Los módulos que trae cada repositorio dejan de contarse y de reportarse** (core
  1.55.0). Lo que Odoo necesita —las carpetas del `addons_path`— no cambia.

## [1.67.0] — 2026-09-20

### Changed
- **Un submódulo se trae por SSH con su clave y un addon añadido por HTTPS con la cuenta**,
  sin cruces: ninguna credencial se ofrece ya por un transporte que no la entiende
  (core 1.54.0).

## [1.66.0] — 2026-09-20

### Fixed
- **Comprobar el acceso a un repositorio privado dejaba de funcionar para todo el
  entorno.** Preguntar por la dirección HTTPS con claves SSH levantaba
  `invalid credential type` y el trabajo moría antes de probar la dirección `git@…` que sí
  abre: trece submódulos figuraban como "esperando clave" mientras se clonaban cada día
  (core 1.53.0).

## [1.65.0] — 2026-09-20

### Added
- **El registro dice con qué claves se preguntó por cada repositorio** y qué contestó el
  servidor, para poder mirarlo con `journalctl -u dooservice-agent` (core 1.52.0).

## [1.64.0] — 2026-09-20

### Added
- **`dooservice-agent git check <url> --project <proyecto>`**: pregunta a un repositorio
  desde el propio servidor y dice con qué clave se intentó, qué contestó y qué ramas tiene.
  También imprime si el libgit2 de este binario trae soporte de SSH, que es lo único que
  explicaría que `git` clone un repositorio y el agente no pueda ni mirarlo.

## [1.63.0] — 2026-09-20

### Fixed
- **Comprobar el acceso a un submódulo prueba las mismas claves que clonarlo**: la suya y
  la del proyecto, en ese orden. Los repositorios autorizados con la clave del proyecto
  dejan de figurar como "esperando clave" mientras se clonan sin problema (core 1.51.0).

## [1.62.0] — 2026-09-20

### Changed
- **Las claves de submódulo se llaman `dooservice-<proyecto>`**, como la del repositorio
  principal, para reconocerlas en la lista de claves de despliegue de GitHub
  (core 1.50.0).

## [1.61.3] — 2026-09-20

### Fixed
- **Sincronizar un repositorio añadido dejaba de fallar con `'str' object has no
  attribute 'exists'`**, y dos repositorios que se llaman igual dejan de compartir
  carpeta (core 1.49.3).

## [1.61.2] — 2026-09-20

### Fixed
- **Sincronizar los submódulos y abrir una consola de operador fallaban** llamando a
  métodos que la reescritura del servicio de git se había llevado (core 1.49.1).

## [1.61.1] — 2026-09-20

### Added
- **Al comprobar un repositorio, este servidor dice también qué ramas tiene** y cuál
  llama suya, leídas de la misma conexión que ya abría para saber si podía leerlo
  (core 1.49.0). Así la rama se elige de una lista en vez de escribirse de memoria.

## [1.61.0] — 2026-09-20

### Added
- **Este servidor publica su clave de sellado en cada latido**, y con ella el orquestador
  le manda credenciales que solo él puede abrir: ni el broker ni una copia de la base del
  orquestador las leen. La mitad privada se hace aquí la primera vez y no sale de este
  disco (core 1.48.0).
- **Los addons de un entorno se montan en dos rutas**: `/mnt/addons` para el repositorio
  del proyecto y `/mnt/extra-addons` para lo que la plataforma añade, una carpeta por
  repositorio. Un entorno que ya existe sigue funcionando como está; toma las dos rutas
  cuando se vuelve a crear su contenedor.

### Changed
- Clonar y traer código pasan por libgit2 en vez de por la línea de comandos, así que una
  credencial ya no es una cadena visible en la lista de procesos de la máquina.

## [1.60.0] — 2026-09-20

### Fixed
- **Una comparación entre dos entornos salía con cinco diferencias que nadie hizo**: el
  secreto de la base, su uuid, su fecha de creación, la dirección a la que responde y la
  marca del neutralizador. Son la identidad de cada base, no su configuración, y ya no se
  fotografían (core 1.47.0).

## [1.59.0] — 2026-09-20

### Fixed
- **Fotografiar un entorno fallaba con `payload.py: No such file or directory`.** El puente
  montaba su programa desde el árbol de código del SDK, que no existe cuando el agente es
  un binario: Docker creaba el directorio vacío y el contenedor moría desde dentro. Ahora
  ese programa viaja dentro del binario, se escribe en `{data_dir}/bridge` la primera vez
  que hace falta y se reescribe al actualizar el agente (core 1.46.0).

### Added
- `dooservice-agent bridge check` — escribe el programa del puente y dice dónde quedó.
  Sirve para comprobar de un vistazo que este servidor puede abrir un puente, en lugar de
  descubrirlo cuando alguien pide una fotografía.

## [1.58.0] — 2026-09-19

### Added
- **Los trabajos del modo funcional** (core 1.45.0). Este servidor ya sabe fotografiar la
  configuración de un entorno, comparar dos fotos, barrer lo que cambió fuera del catálogo,
  ensayar un pase sobre un clon, llevarlo a producción con copia previa y reversión, correr
  un guion de pruebas y atender el turno de un caso.
- **El gestor de casos junto al de consolas.** Un corredor por caso, sin shell y sin acceso
  a la base: lo que quiera saber del Odoo del cliente lo pide por el puente, y lo que sale
  de este servidor son referencias a registros, nunca sus filas.

### Changed
- Necesita la imagen `ghcr.io/dooservice/dooservice-case-runner:1` para los turnos de caso
  y el borrador de un guion. El resto del modo funcional no depende de ella.

## [1.57.0] — 2026-09-18

### Fixed
- **Un proyecto publicado no respondía aunque el túnel estuviera arriba** (core 1.44.0).
  Faltaba la ruta hacia el relé por la interfaz del túnel, así que este servidor
  contestaba por su puerta de enlace de siempre y la respuesta se perdía en el router
  del cliente. Se aplica al volver a publicar el proyecto, sin tocar nada a mano.

## [1.56.1] — 2026-09-18

### Fixed
- **Actualizar no reescribía la unidad de systemd.** El actualizador llamaba a un
  comando que no existe —es `agent install`, no `systemd install`— y encima callaba el
  fallo, así que un servidor actualizado a 1.56.0 se quedaba con la unidad anterior: sin
  `CAP_NET_ADMIN`, y por tanto sin poder abrir el túnel hacia el relé. Ahora lo hace
  bien y, si falla, lo dice y explica qué ejecutar.

### How to apply
- Quien ya actualizó a 1.56.0 no necesita reinstalar: basta
  `sudo dooservice-agent agent install && sudo systemctl restart dooservice-agent`.

## [1.56.0] — 2026-09-18

### Added
- **Un servidor privado puede abrir un túnel de salida hacia un relé** (core 1.43.0), que
  es lo que permite publicar uno de sus proyectos en internet sin abrir un solo puerto
  en el router del cliente. El servidor genera su clave, la privada no sale de la
  máquina, y el túnel solo acepta tráfico del relé.
- El servicio pide ahora `CAP_NET_ADMIN` —una capacidad concreta, no root— porque crear
  una interfaz de red lo requiere, y el instalador añade `wireguard-tools`. Los
  servidores ya instalados reciben ambas cosas al actualizar con `update.sh`, que
  reescribe también la unidad de systemd.

## [1.55.0] — 2026-09-18

### Fixed
- **El instalador de Windows abre los puertos 80 y 443 en el firewall de Windows.** Solo
  ajustaba el firewall de Hyper-V, y con red *mirrored* una petición a la dirección del
  equipo la filtra antes el firewall de Windows, que bloquea todo lo entrante sin regla
  explícita: dentro de Ubuntu todo respondía y desde cualquier otro equipo de la red la
  conexión ni llegaba a establecerse. Las reglas se limitan a la red local, que es donde
  vive este servidor. Si ya lo instalaste, vuelve a ejecutar el script o crea las reglas
  a mano.
- **El propio equipo también alcanza sus instancias.** El `.wslconfig` que escribe el
  instalador añade `hostAddressLoopback=true`: sin esa clave, una petición desde Windows
  a su propia dirección no llega a Ubuntu, así que todos los equipos de la red abrían los
  entornos menos el que hace de servidor. Ya no hace falta tocar el fichero `hosts`.

## [1.54.0] — 2026-09-18

### Fixed
- **Un entorno con workers ya responde en un servidor privado** (core 1.42.0). Su router
  de long polling nombraba un emisor de certificados que en modo privado no existe, y
  Traefik descarta sin ruido el router entero: el entorno se quedaba sin ruta y la
  petición HTTPS moría por tiempo de espera. Los entornos ya creados lo reciben al
  volver a desplegarse.

## [1.53.0] — 2026-09-18

### Fixed
- **Un servidor privado ya no intenta validar sus dominios por HTTP-01.** El alta le dice
  ahora de dónde salen sus certificados y `bootstrap configure` lo aplica, así que una
  máquina instalada con `--private` arranca esperando el certificado que emite el
  orquestador validando por DNS, en vez de pedirle a Let's Encrypt que alcance una
  dirección de la red local. Requiere orchestrator 17.8.0; contra uno anterior, que no
  manda ese dato, se comporta como antes.

## [1.52.0] — 2026-09-18

### Fixed
- **PgDog deja de aparecer como «unhealthy»** y **Postgres deja de matar las conexiones del
  pool** (core 1.41.0). Lo primero era una comprobación de salud que usaba una herramienta
  que su imagen no trae; lo segundo, un `idle_session_timeout` que cerraba conexiones
  agrupadas y devolvía el error a Odoo. Los servidores ya instalados lo reciben al recrear
  esos dos contenedores: `docker rm -f dooservice-pgdog dooservice-postgres-backend` y
  `dooservice-agent bootstrap start`. Los datos están en su volumen y no se tocan.

## [1.51.8] — 2026-09-18

### Added
- **El instalador comprueba el 80 y el 443 antes de empezar**, conectándose a ellos en vez
  de mirar la tabla de sockets: en WSL con red en modo espejo, lo que ocupa el puerto vive
  del lado de Windows —el filtro web de FortiClient, IIS, cualquier servidor local— y no
  aparece en la tabla de esta máquina. Si algo responde, se detiene antes de tocar nada y
  dice qué mirar. Si quien responde es el proxy de este mismo servidor, sigue: reinstalar
  una máquina que ya funciona no es motivo para negarse.

## [1.51.7] — 2026-09-18

### Fixed
- **El error de la infraestructura daba por hecha una causa que no era.** Decía que casi
  siempre es la máquina sin llegar al registro, y en un Windows con WSL lo normal es que
  sean los puertos: Traefik responde en el 80 y el 443 y no puede compartirlos. Ahora el
  mensaje cuenta las dos, cada una con el comando para comprobarla.

### Added
- **El instalador de Windows mira el 80 y el 443 antes de empezar** y, si están ocupados,
  dice con qué nombre —IIS, el servicio de publicación web, lo que sea— en vez de dejar
  que falle ocho pasos después como un error de Docker. Con la red en modo espejo, los
  puertos de Windows son los del servidor.

## [1.51.6] — 2026-09-18

### Fixed
- **Una instalación que se cortaba a mitad dejaba el agente sin poder leer sus
  credenciales.** El paso que entrega el directorio de datos al usuario del servicio iba
  después de levantar Postgres, PgDog y Traefik, así que si algo fallaba ahí —una imagen
  que no se pudo bajar, por ejemplo— las credenciales que el alta acababa de escribir
  seguían siendo de root, y el agente arrancaba y moría en bucle con un `Permission
  denied` que no decía de dónde venía. Ahora se entregan antes de levantar nada, y otra
  vez al terminar para recoger lo que esos servicios escriben. El mensaje de error de ese
  paso incluye también el `chown`, para quien tenga una máquina a medio instalar.

## [1.51.5] — 2026-09-18

### Changed
- **El instalador ya no pregunta nada.** La región, la dirección de NATS y la dirección de
  este servidor eran tres preguntas con la respuesta ya sabida, y cada una era una
  oportunidad más de contestar mal: la dirección venía rellenada con la pública, así que un
  portátil que aceptara ese valor publicaba sus instancias en su propio router. Ahora la
  dirección se detecta —la pública, o la de su red cuando se instala con `--private`—, la
  región sale de la zona horaria de la máquina y NATS es la de la plataforma. Los tres
  siguen pudiendo darse con `--ip`, `--region` y `--nats`.

### Fixed
- **El instalador de Windows cerraba la ventana al fallar.** Terminaba con `exit`, y como
  se ejecuta dentro de la sesión de PowerShell de quien lo lanza, eso cierra su consola —y
  con ella el mensaje que explicaba qué había pasado, que era lo único que necesitaba
  leer—. Ahora se detiene dejando la ventana abierta.

## [1.51.4] — 2026-09-18

### Fixed
- **El instalador de Windows no veía los Ubuntu ya instalados.** Dos motivos, los dos
  arreglados: en una reescritura se perdió la línea que pedía la lista, así que la lista
  estaba vacía y todas las opciones salían como «instalar uno nuevo»; y `wsl.exe` contesta
  sus listados en UTF-16, que PowerShell lee como si fuera otra cosa y devuelve nombres
  con un carácter nulo entre cada letra, que no coinciden con nada. Ahora se lee con la
  codificación correcta y se restablece la anterior.
- Una distribución que nunca se ha abierto no contesta qué versión es; en vez de
  ignorarla, aparece en la lista como «version unknown». El instalador de dentro se niega
  igual si resulta ser demasiado antigua, así que probar no cuesta nada.

## [1.51.3] — 2026-09-18

### Fixed
- **El instalador de Windows pregunta en qué Ubuntu instalar.** Antes buscaba exactamente
  `Ubuntu-24.04`, así que una máquina con `Ubuntu` a secas acababa con una segunda
  distribución al lado sin que nadie lo pidiera. Ahora mira qué versión tiene cada una,
  descarta las anteriores a la 24.04 —sin tocarlas— y enseña una lista con las que sirven
  y con las que podrían instalarse nuevas, para elegir. Cada distribución es una máquina
  aparte, con sus ficheros y su Docker, y en cuál vive el servidor no es una decisión que
  tomar por nadie. Con una sola opción no pregunta, y `DOOSERVICE_DISTRO` la elige sin
  preguntar.
- **No borra, renombra ni sustituye ninguna distribución.** Si hace falta una nueva, se
  instala al lado y se dice.
- **Ubuntu 22.04 dejó de anunciarse como compatible**, en Linux y en Windows. Nunca lo
  fue: el agente es un binario construido sobre 24.04, así que en una 22.04 no llega ni a
  arrancar. Ahora el instalador lo dice y se detiene, en vez de dejar un servidor que no
  levanta. De 24.04 en adelante; por encima de 26.04 avisa de que no está probado.

## [1.51.1] — 2026-09-18

### Fixed
- **El instalador de Windows salía con caracteres rotos.** El script viaja como texto plano
  y la consola de PowerShell no lo decodifica como UTF-8, así que los recuadros y las
  marcas de las secciones aparecían como pares de símbolos. Ahora todo lo que imprime es
  ASCII.

## [1.51.0] — 2026-09-18

### Added
- **`--uninstall` en el instalador.** Deshace lo que dejó puesto, en el orden que mantiene
  la máquina en pie mientras ocurre: el servicio, después lo que ese servicio levantaba
  —Postgres, PgDog y Traefik— y por último el binario y su usuario. **Las instancias y sus
  bases de datos se quedan**, porque un servidor se retira de la plataforma mucho más a
  menudo de lo que alguien quiere destruir lo que hay dentro. Con `--purge` se borra
  también eso: contenedores, volúmenes y `/var/lib/dooservice`, sin vuelta atrás. Docker no
  se toca, que no es solo suyo.

## [1.50.1] — 2026-09-18

### Fixed
- **`install-wsl.ps1` se publica con el resto.** El script para Windows entró en la 1.50.0
  pero el paso que lo sube a `get.dooservice.sh` no, así que el comando que enseñaba el
  panel descargaba un fichero que no estaba. Esta versión no cambia nada más: existe para
  que salga publicado.

## [1.50.0] — 2026-09-18

### Added
- **`--private` en el instalador.** Toma la dirección que la máquina tiene en su propia red
  en lugar de preguntarle a internet —que devuelve el router que comparte toda la oficina—
  y le dice al orchestrator que este servidor es privado, así que aparece en el panel como
  lo que es sin que nadie tenga que ir a cambiarlo.
- **`install-wsl.ps1`, el instalador para Windows.** Comprueba que el Windows es 11,
  instala WSL con Ubuntu si falta, deja la red de WSL en modo espejo —sin eso, lo que
  escucha dentro es invisible para el resto de la red, que es justo donde tienen que
  llegar las instancias— abre el cortafuegos de Hyper-V y ejecuta dentro el instalador de
  siempre con `--private`. Es la mitad del trabajo que Linux no puede hacer por sí mismo.

### Changed
- El instalador avisa si la versión de Ubuntu no es una de las probadas (22.04 o 24.04) y
  explica, cuando no es Ubuntu, por qué no puede seguir.

## [1.49.0] — 2026-09-18

### Fixed
- **Si la infraestructura no arranca, el instalador dice por qué y dónde seguir.** Bajar las
  tres imágenes es lo primero que hace la máquina contra internet, y lo primero que falla
  cuando su red no es lo que parece. Antes se cortaba con un error de la librería de Docker
  que además mentía —«No such image», sobre una imagen que sí existe (core 1.40.0)—. Ahora
  el mensaje trae el motivo real, el `docker pull` con el que comprobarlo, qué mirar según
  lo que responda, y los dos comandos con los que terminar la instalación sin repetirla: el
  agente ya está instalado y el servidor ya está reclamado.

## [1.48.0] — 2026-09-18

### Removed
- **El servicio de capturas** (core 1.39.0): corría en todos los servidores, respondía en
  el subdominio de la máquina y sostenía un certificado para él, y nadie le pedía nunca una
  captura. Al actualizar, el agente lo retira de la máquina; el orchestrator retira el
  registro DNS que lo apuntaba. `dooservice bootstrap status` ya no lo lista.

## [1.47.0] — 2026-09-17

### Changed
- **El instalador ya no pregunta cuando no hay nadie a quien preguntar.** Una máquina
  recién creada ejecuta `install.sh` desde cloud-init, antes de que nadie entre por SSH:
  ahí no hay terminal, y cada pregunta sin responder abortaba la instalación con un
  `/dev/tty: No such device or address`. Ahora, sin terminal, vale el valor por defecto
  —la IP la detecta él mismo, como siempre— y una pregunta que no lo tiene se convierte en
  un error claro diciendo qué opción falta. Con terminal no cambia nada.

### Removed
- `ask_secret` y `confirm`, que no los llamaba nadie.

## [1.46.1] — 2026-09-17

### Fixed
- **Los entornos de Odoo 20 respondían 502** (core 1.38.1): Odoo 20 escucha por defecto
  solo dentro de su contenedor, así que el proxy no lo alcanzaba. Los entornos existentes
  lo reciben al reconstruirse; los nuevos, desde que nacen.
- El healthcheck del contenedor ya no pregunta a `localhost`, que daba `healthy` aunque el
  entorno fuera inalcanzable.

## [1.46.0] — 2026-09-17

### Fixed
- **El filtro de base de datos de los entornos** (core 1.38.0): el `odoo.conf` lo escribía
  con un nombre que Odoo no reconoce. Los entornos que ya existen lo reciben al
  reconstruirse; los nuevos, desde el primer arranque.

### Added
- **Odoo 20.** No hizo falta cambiar nada aquí: la versión ya era una cadena libre. El
  servidor descarga `dooservice-odoo:20.0` y `dooservice-operator:20.0` al crear el primer
  entorno de esa versión.

## [1.45.0] — 2026-09-16

### Removed
- **El agente implementador de IA** (core 1.37.0). El agente deja de atender casos y
  conjuntos de cambios y ya no se suscribe a sus temas NATS. La consola con Claude Code y
  opencode no cambia.

### Changed
- **Al arrancar borra lo que dejaron los casos** en el servidor: sus conversaciones y la
  tabla que devolvía los datos personales reales a los marcadores. Nada los usa ya.

## [1.44.1] — 2026-09-16

### Fixed
- **Ensayar y aplicar funcionan desde el binario.** El script que ejecuta los pasos dentro
  de Odoo no se importa, se lee del disco, y PyInstaller solo empaqueta lo importado: el
  binario no lo llevaba y todo ensayo fallaba con `No such file or directory`. Ahora va en
  el spec como dato. Incluye core 1.36.1.

## [1.44.0] — 2026-09-16

### Added
- **Ensaya y aplica conjuntos de cambios** (core 1.36.0). Atiende `ai.changeset.rehearse`
  y `ai.changeset.apply`: ejecuta los pasos de un plan con el ORM de Odoo en un contenedor
  de un solo uso junto al entorno, nunca ensaya en producción y, al aplicar, hace copia de
  seguridad, comprueba que producción no cambió desde el ensayo y restaura la copia si un
  paso falla.

## [1.43.1] — 2026-09-16

### Fixed
- **`--name` en el instalador ya decide el nombre del servidor.** El alta ocurre antes de
  escribir la configuración, así que el nombre no llegaba a ella y el servidor se reclamaba
  con el `hostname`: quedaba dado de alta con un nombre y corriendo con otro, con unas
  credenciales NATS que rechazaban todas sus suscripciones y el servicio reiniciándose en
  bucle. El instalador pasa ahora el nombre al alta, y `dooservice-agent enroll` acepta
  `--name` para reclamar un servidor a mano con el nombre correcto.

## [1.43.0] — 2026-09-16

### Added
- **Certificado en servidores sin puertos abiertos** (core 1.35.0): el agente genera su
  clave privada, que no sale de la máquina, entrega una CSR al orchestrator y sirve el
  certificado que le devuelve. Traefik lo recoge de un directorio vigilado, así que la
  renovación no corta ninguna conexión. Necesita `openssl`, que Ubuntu ya trae.

## [1.42.0] — 2026-09-15

### Added
- **Casos de implementación y perfil de empresa** (core 1.34.0): el agente pasa a cada turno
  el agente del caso (`implementer`) y el perfil de empresa, publica el plan de configuración
  que propone el runner y atiende `ai.profile.discover`, que arranca el runner en modo perfil
  con el rol de solo lectura del entorno. Necesita la imagen
  `ghcr.io/dooservice/dooservice-case-runner:1` en su versión 1.1.0: en un servidor que ya
  tenía la anterior hay que actualizarla con `docker pull`.

## [1.41.0] — 2026-09-15

### Added
- **Casos de IA de solo lectura** (core 1.33.0): el agente responde preguntas de negocio
  sobre producción y desarrollo con un runner endurecido por pregunta, con Anthropic u
  OpenAI según el caso. Anuncia `ai-case/1` solo si su conexión NATS tiene los subjects de
  casos, y al arrancar limpia los runners que dejó una ejecución anterior. Hace falta la
  imagen `ghcr.io/dooservice/dooservice-case-runner:1` en el servidor; si no está, la
  descarga la primera vez.

## [1.40.0] — 2026-09-15

### Added
- **La IA de la consola responde en el idioma del usuario** (core 1.32.0): el agente pasa
  al contenedor operator el idioma con el que se abrió la consola.

## [1.39.0] — 2026-09-15

### Changed
- **Claude Code y opencode abren también en entornos sin repositorio** (core 1.31.0),
  en modo configuración. El operator de esos entornos monta los addons vacíos y de solo
  lectura, así que no se puede instalar código que el entorno no tiene.

## [1.38.0] — 2026-09-15

### Changed
- **Límite de memoria de Odoo en megabytes exactos** (core 1.30.0), no redondeado a
  gigabytes enteros: es lo mismo que reserva el orchestrator, y en un servidor pequeño
  deja caber un entorno de desarrollo junto a una producción. Aplica a los contenedores
  creados o reconstruidos desde esta versión.

### Fixed
- **Un clon ya no copia los workers del entorno de origen** (core 1.30.0): usa los que
  manda el orchestrator.

## [1.37.0] — 2026-09-11

### Removed
- **La consola `odoo`** (core 1.29.0). El agente ya no abre shells dentro del contenedor
  que sirve un entorno; toda consola corre en su contenedor operator.

### Fixed
- **opencode no arrancaba en la consola** (core 1.29.0): `/tmp` del operator se monta
  ahora con `exec`, donde opencode desempaqueta y carga su biblioteca nativa.

## [1.36.0] — 2026-09-11

### Added
- **Consolas operator: terminal, Claude Code y opencode** (core 1.28.0). El daemon pasa
  al gestor de consolas el directorio de sus sockets y el descargador de imágenes
  operator, que en segundo plano trae la imagen de cada versión de Odoo con entornos de
  desarrollo en el servidor y la refresca cada seis horas.

- **El heartbeat anuncia `operator/{versión}`** por cada imagen operator presente,
  además de `console/1`: una consola en operator no se ofrece hasta que su imagen está.

- **Al arrancar limpia lo que dejó una ejecución anterior**: quita los operator y sus
  redes que siguieran vivos y recupera y sanea sus copias de trabajo antes de atender
  nada.

## [1.35.0] — 2026-09-11

### Added
- **El agente lleva consolas de terminal** (core 1.27.0). El daemon construye el gestor
  de consolas en cuanto conecta a NATS, lo pasa al dispatcher para que `console.open` y
  `console.close` lleguen a él, y cierra las sesiones vivas al apagarse, con motivo,
  para que ninguna fila de auditoría del orchestrator se quede abierta.

- **El heartbeat anuncia `console/1`**, pero solo si el JWT con el que conectó le
  permite los sujetos de consola. Unas credenciales antiguas no los llevan, y la
  conexión conserva el JWT con el que se autenticó hasta que reconecta: tras recibir
  credenciales nuevas del orchestrator hace falta reiniciar el agente para que la
  consola aparezca.

### Fixed
- **Una consulta lenta dejaba al servidor sin responder a las demás** (core 1.27.0).
  Cada consulta síncrona se atiende ahora en su propia tarea.

## [1.34.3] — 2026-08-26

### Fixed
- **Clonar un entorno seguía sin neutralizar sus módulos propios** (core 1.26.2). El
  arreglo de 1.34.2 montaba el directorio de addons, pero en un clonado ese directorio
  todavía no existe cuando se importan los datos: el repositorio se clona treinta pasos
  después.

  Un clonado neutraliza ahora dos veces: al importar, que desactiva de inmediato los cron
  y el correo de los módulos base, y otra vez tras clonar el repositorio, que es la que
  aplica el `neutralize.sql` de cada módulo propio y de la OCA.

## [1.34.2] — 2026-08-26

### Fixed
- **Neutralizar dejaba intactos todos los módulos que no son de Odoo** (core 1.26.1). Un
  entorno clonado desde producción decía haberse neutralizado, y sus módulos propios y de
  la OCA seguían con las credenciales, los cron y los servidores de correo de producción.

  El contenedor efímero que neutraliza montaba el `odoo.conf`, que nombra
  `/mnt/extra-addons`, pero no montaba ese volumen. Odoo descarta con un aviso —no con un
  error— cualquier ruta de `addons_path` que no exista en disco, así que neutralizaba solo
  los módulos base sin fallar en ningún punto.

  Afecta a los dos caminos: el neutralize suelto y el del clonado. Los entornos clonados
  antes de esta versión siguen sin neutralizar y hay que volver a neutralizarlos.

## [1.34.1] — 2026-08-26

### Changed
- **Los backups nuevos se guardan bajo la organización a la que pertenece el servidor**
  (core 1.26.0). Este lado manda el proyecto y el origen; la ruta la compone el
  orchestrator, que es quien sabe de quién es este servidor. Lo ya subido no se mueve y
  se sigue descargando igual.

- El nombre del fichero pasa a ser `20260826T143000Z-scheduled-full.zip`: ordenable, y
  con el origen a la vista sin tener que cruzarlo con la base.

## [1.34.0] — 2026-08-26

### Changed
- **Un entorno conserva un histórico, no un solo backup.** El planificador retiraba
  todos los programados anteriores en cuanto había uno nuevo, así que quien descubría
  el lunes que algo se rompió el viernes solo tenía el de anoche — con el problema ya
  dentro.

  Ahora se guardan 7 diarios, 4 semanales y 3 mensuales, más los 3 últimos pre-deploy y
  los 5 últimos manuales (core 1.25.0). Se aplica después de cada backup programado, y
  el orchestrator puede pedirla a demanda con `backup-storage --prune`.

  Un backup que un despliegue todavía necesita para revertir no se retira aunque le
  toque por antigüedad: eso es lo que hace que una revisión reversible lo siga siendo.

## [1.33.1] — 2026-08-26

### Fixed
- **Un servidor podía quedarse guardando los backups en su disco sin decir por qué.**
  Si le faltaba el `orchestrator_url`, o no encontraba su identidad de NATS, no pedía
  destinos y no registraba nada. Un backup que se queda en el servidor porque así lo
  decide el plan y otro que se queda por un fallo de configuración se veían idénticos,
  y la diferencia solo aparecía al intentar descargarlo. Ahora lo dice en el log, con
  el motivo concreto (core 1.24.1).

- **`orchestrator_url` se lee de un solo sitio.** Va en el nivel raíz del `agent.toml`,
  el mismo que se usa para enrolar y renovar credenciales. El SDK dejó de leerlo
  también de la tabla `[sdk]`, donde TOML lo asignaba si la línea quedaba por debajo de
  la cabecera de sección — y donde el agente lo sobrescribía después con el valor vacío
  de la raíz (core 1.24.2).

### Upgrading
Comprueba que la clave está **antes** de `[sdk]`. Este comando lo dice:

    awk '/^\[/{s=$0} /orchestrator_url/{print NR": "(s==""?"RAIZ (correcto)":"dentro de "s" (mover arriba)")}' /var/lib/dooservice/agent.toml

Y para ver a dónde va un backup, o por qué no va a ninguna parte:

    sudo journalctl -u dooservice-agent --since "10 min ago" | grep -i backup

## [1.33.0] — 2026-08-26

### Changed
- **Este servidor ya no guarda credenciales de almacenamiento.** `[sdk.s3]` desaparece
  del `agent.toml` y el instalador deja de preguntar por S3. Era la última clave en
  texto plano en una máquina que administra su cliente.

  Los backups siguen subiéndose desde aquí, porque es donde están los ficheros: lo que
  cambia es que el agente pregunta al orchestrator dónde ponerlos y sube con las URLs
  firmadas que recibe. Sin orchestrator al que preguntar, o con una organización cuyo
  plan mantiene los backups en su servidor, el fichero se queda en este disco — que es
  donde vivían todos antes de que hubiera otro sitio.

### Fixed
- **Un backup automático que fallaba dejaba al entorno sin ninguno.** El planificador
  borraba los backups programados anteriores *antes* de crear el nuevo, así que un
  fallo se llevaba por delante la copia que quedaba, justo en el momento en que más
  falta hacía. Ahora crea primero y retira después.

### Upgrading
Borra `[sdk.s3]` del `agent.toml` — se ignora, pero es donde está la clave. Comprueba
que ya no queda ninguna:

    sudo grep -n "secret_key\|access_key" /var/lib/dooservice/agent.toml

## [1.32.1] — 2026-08-26

### Fixed
- **Capture's subdomain is now the agent id, so the record published for it matches.**
  The orchestrator publishes this server's own name from the id it knows the server by;
  capture derived its hostname separately, from `capture_hostname` or the OS hostname.
  They agree on every real install — both fall back to the same hostname — but nothing
  made them, and where they diverged the service answered on a name nobody had
  published. It is now set from the agent id at startup.

## [1.32.0] — 2026-08-26

### Changed
- **This server no longer holds DNS credentials, or decides its own domain.** Both
  moved to the orchestrator. `[sdk.dns]` is gone from `agent.toml` entirely, and
  `[sdk.proxy]` with it; the installer stops asking for a base domain, an ACME email
  or a provider token. What that removes is a Cloudflare token in plaintext in the
  config file, in the agent's own database, and in the Traefik container's
  environment — on a machine its customer administers.

  The orchestrator hands the domain over when the server is claimed, and the agent
  keeps it in `{data_dir}/proxy.json` so `bootstrap configure` has something to read.
  Afterwards it arrives over NATS as `proxy.configure`. Certificates come from HTTP-01,
  which needs the record to exist and nothing else — and the orchestrator creates it
  before this server is ever asked to serve the name.

  `bootstrap configure` loses `--base-domain`, `--acme-email`, `--dns-provider` and
  `--use-wildcard`: there is nothing left for them to set. `install.sh` loses
  `--domain`, `--acme-email` and `--dns-provider`, along with the whole DNS
  questionnaire.

- **The heartbeat reports this server's address instead of its domain.** The domain was
  something this machine asserted; the address is something only it can see. `server_ip`
  is detected on each start and can be set in `agent.toml` when the detected one is not
  how the world reaches this server.

### Upgrading
Existing servers keep working. An old `agent.toml` still loads: unknown keys are
skipped rather than rejected, so `[sdk.dns]` is dropped outright and what remains of
`[sdk.proxy]` is parsed and never consulted again. Delete both — deleting `[sdk.dns]`
is what actually takes the token off the disk.

Then run `dooservice-agent enroll --force`, or `platform-domain` from the orchestrator,
to receive the platform domain. Until one of those happens the server keeps serving the
domain already in its database.

## [1.31.2] — 2026-08-21

### Fixed
- **Core 1.22.2**: the database health report's table query was ambiguous and came
  back empty. It works now — the size, the heaviest tables and the Odoo bloat checks
  all answer.

## [1.31.1] — 2026-08-21

### Fixed
- **Core 1.22.1**: the database health report now says why it could not read a
  database instead of only that it could not, and still reports the size when the
  database itself refuses a connection.

## [1.31.0] — 2026-08-21

### Added
- **Core 1.22.0**, which brings `query.db_health`: the agent can now be asked what is
  making an environment's Odoo database big — the heaviest tables, and the places Odoo
  grows on its own. Read-only; nothing is deleted from a customer's database on our
  say-so. The handler comes with the SDK, so there is nothing to configure here.

## [1.30.0] — 2026-08-20

### Removed
- **`dedicated` in `agent.toml`, and `--pool` in the installer.** They chose between
  taking work from a shared region queue and taking only what is addressed to this
  server. There is no shared pool any more, so there is one behaviour left — and the
  flag's default was the wrong one: an `agent.toml` that never mentioned it subscribed
  to the region.

  Orchestrator 15.0.0 stopped granting those subjects in the credentials it mints, so
  **an agent still subscribing to them fails on its next restart**. Only a server
  installed with `--pool` is affected; the installer has always written
  `dedicated = true` otherwise.

  Nothing has to be edited on an existing server: an unknown key in `agent.toml` is
  ignored, so the old line can stay or go.

### Changed
- Core packages move to 1.21.0.

## [1.29.0] — 2026-08-16

### Fixed
- **Core 1.20.2.** A submodule pinned outside its default branch — anything with
  `branch = v18.2` — failed the whole provision with `object not found - no match for
  id`, taking the environment down with it. Submodules are left to `git` now, which
  fetches the pinned commit shallowly instead of guessing at a branch tip.

### Changed
- `git` is required on the host, and the installer now installs it if missing.

## [1.28.0] — 2026-08-15

### Added
- **Core 1.20.0.** A submodule that refuses no longer takes the environment down with
  it: the ones that come are checked out, the rest are reported, and the new
  `submodule.sync` job finishes them once their keys are in place.

## [1.27.0] — 2026-08-13

### Added
- **The heartbeat names each environment it measured.** Two development environments
  on one project reported identically, so a storage breakdown could not tell them
  apart.

## [1.26.1] — 2026-08-13

### Fixed
- **1.26.0 would not start.** It carried core 1.18.0, whose `AgentTransport` had been
  reverted to a state from before credentials-only authentication, so every agent
  crash-looped with `auth_options() takes 1 positional argument but 3 were given`.
  Fixed in core 1.18.1.

## [1.26.0] — 2026-08-13

### Added
- **The heartbeat carries what each environment consumes**: workers, the Postgres
  database, the container filestore, and backups by where they are kept. This is what
  the platform will bill from, and it is reported rather than asked for — a server
  that is switched off answers no questions, and its data is still occupying disk.

  Sizes are measured hourly and repeated in between, because `du` walks every file in
  a filestore. A failure collecting usage costs the usage and never the heartbeat: an
  agent that went quiet over a filestore it could not measure would look offline,
  which is a worse lie than a missing sample.

## [1.25.1] — 2026-08-12

### Changed
- **The install summary says which queue the agent joined.** `--pool` decides one
  thing, and it is the one thing the install leaves no visible trace of: whether the
  daemon subscribes to `workers-<region>`, the shared queue every pool machine pulls
  from. The domain ends up in DNS and the credentials in the file, but that
  subscription lived only in `dedicated = …`.

## [1.25.0] — 2026-08-12

### Changed
- **The installer asks for everything again, on every server.** DNS and S3 were held
  back on a dedicated install, to be set from the dashboard once the server was
  claimed. That put the DNS account out of reach until after the proxy had already
  tried to use it: Traefik asks for certificates the moment it starts, so the first
  thing an owner saw was a certificate that would not issue, for a record nothing had
  created.

  A server is configured where it is installed now, pool or dedicated. The dashboard
  shows what a server is and lets its owner remove it.

## [1.24.0] — 2026-08-12

### Fixed
- **The agent could read its database and not write it.** The installer handed
  `/var/lib/dooservice` to the service user right after enrollment, then ran
  `bootstrap configure` and `bootstrap start` as root — which is where the database is
  created. So it ended up owned by root, while the daemon runs as `dooservice`.

  Readable but not writable is the worst shape for it: the agent started, connected
  and reported in as healthy, then failed the first time anything asked it to
  remember something. Saving settings from the dashboard came back as `attempt to
  write a readonly database`. The handover now happens after everything root does.

### Changed
- **`update.sh` repairs that ownership on the way past.** Every server installed
  before this version has it, and every server passes through an update eventually.

## [1.23.0] — 2026-08-12

### Fixed
- **A dedicated install ended without an agent running.** 1.22.0 stopped asking for
  the base domain, but `bootstrap configure` requires one, so the installer aborted
  there — before it ever started the daemon. The server enrolled, appeared in the
  dashboard, and then went offline.

  The domain is asked again. It is a property of the machine, like its address, and
  the proxy cannot come up without one: an install that ends with nothing serving is
  not an install.

### Changed
- `--pool` now decides only what it should: whether to ask for DNS and S3
  credentials. Those are secrets with their own screen, and asking for them over SSH
  means asking before anyone has explained why — so a server an organization owns
  waits for the dashboard. A pool machine has no dashboard offering them, because it
  hosts several organizations and one of them changing these would change them for
  the rest.

### Requires
- core 1.16.0.

---

## [1.22.0] — 2026-08-12

### Changed
- **The installer only asks about the domain, DNS and S3 with `--pool`.** Those are
  the dashboard's on a server an organization owns, so asking during install means
  asking someone to decide over SSH what they are about to be shown a screen for —
  and to hand over a DNS token before anyone has explained why.

  A pool machine still answers all of it here. It belongs to the platform, hosts
  several organizations at once, and has no dashboard to set them in: one tenant
  changing its proxy would be changing it for the rest.

- `dedicated` follows from the same flag rather than being hardcoded true. A pool
  machine pulls from its region's shared queue; a server an organization brought
  hears only what is addressed to it.

---

## [1.21.0] — 2026-08-12

### Added
- **`update.sh`**, published beside the installer:

      curl -fsSL https://get.dooservice.sh/update.sh | sudo bash

  There was no way to move a running server to a newer release short of curling a
  file over the binary by hand. This downloads, proves the new binary runs, replaces
  it in one move and restarts the daemon — a truncated download used to install
  happily and fail later with an error about anything but the download.

  Bash rather than a subcommand of the agent: the file being replaced is the one that
  would be doing the replacing.

---

## [1.20.0] — 2026-08-12

### Changed
- **`agent.toml` seeds the agent's settings, and stops there.** Proxy, DNS and S3 are
  copied into the agent's own database on first boot and are not read from the file
  again. A server an organization owns is configured from the dashboard after that;
  editing the file on a running agent changes nothing.

  On a shared pool machine the file remains the only place these are set. The
  dashboard does not offer them, because one tenant changing the proxy would be
  changing it for every other tenant on the same server.

### Requires
- core 1.15.0 and orchestrator 11.2.0.

---

## [1.19.2] — 2026-08-12

### Changed
- The installer no longer sets `DOOSERVICE_AGENT_CONFIG`. It pointed at
  `/var/lib/dooservice/agent.toml`, which is already where every command looks and
  where the installer writes — setting it said the default could not be trusted.
  Dropping the `--config` flags in 1.19.1 was the whole fix.

---

## [1.19.1] — 2026-08-12

### Fixed
- **The install died at its last step.** `bootstrap configure` and `bootstrap start`
  do not take `--config` — only `enroll`, `serve` and `agent install` do — so a run
  that had already claimed the server, written its config and installed the unit
  ended on `Unknown option: --config`.

  The flag is simply gone: `/var/lib/dooservice/agent.toml` is where the installer
  writes and where every command already looks.
- `useradd` warned on every install that uid 1500 is above `SYS_UID_MAX`. The fixed
  uid is deliberate — files in Docker volumes keep one owner across rebuilds — and
  `--no-create-home` with a nologin shell already gives what `--system` was there
  for, so `--system` is gone.

---

## [1.19.0] — 2026-08-12

### Changed
- **Releases are published to R2**, under `get.dooservice.sh`:

      install.sh
      agent/<version>/dooservice-agent
      agent/latest/dooservice-agent

  Every version keeps its own path, so an install can be pinned with
  `--agent-version` and a machine rebuilt next year gets the same binary; `latest`
  is the copy that moves. The installer is published from there too, beside the
  binary it installs — the two are one artefact, and someone running the current
  installer should never end up with last month's agent.

  This replaces the GitHub release as the download path. The repository is
  private, so a release asset needs a token an installer piped from curl cannot
  carry.

### Requires
- Repository variable `R2_BUCKET`, and secrets `CLOUDFLARE_API_TOKEN` (with
  Workers R2 Storage: Edit) and `CLOUDFLARE_ACCOUNT_ID`.

---

## [1.18.0] — 2026-08-12

### Changed
- **The installer rewritten.** It claims the server first, so a spent or mistyped
  token costs seconds instead of a filled-in questionnaire, and everything after
  runs on a server that already has an identity. Then it asks only for what is
  genuinely the customer's: the domain their instances answer on, the public IP —
  detected, and offered as the default — and an email for certificate notices.
- **DNS and S3 are optional, and say so.** They were nine-provider menus in the
  middle of the flow; TLS works over HTTP-01 with no credentials at all, and
  backups stay on local disk unless asked otherwise. Both take flags for an
  unattended install.
- Every setting has a flag, so a fully non-interactive install is possible.
- `dooservice-agent enroll` takes `--orchestrator`, which is what lets the
  installer claim a server before writing any config.

### Fixed
- **The download never worked.** It pointed at `dooservice/dooservice-agent`,
  which is not the repository, over an unauthenticated `curl` against a private
  one. Both give 404. It now takes a URL, and refuses to install a file that does
  not run — a truncated download used to install happily and fail later with an
  error that said nothing about downloading.
- **Credentials were left owned by root.** Enrollment runs as root and the daemon
  does not, so the agent could not read its own identity. The data directory is
  handed over after enrolling.
- **The summary claimed success over a broken install.** A failed enrollment only
  warned, and the run ended in green on a server that could never connect. Each
  step now stops on failure and says what to run to recover.

---

## [1.17.0] — 2026-08-12

### Changed
- The `.creds` format is read from `dooservice_transport.credentials` instead of a
  local copy. The orchestrator writes these documents from a release that ships
  separately, so both sides now read the layout from one module. This agent keeps
  the part that is actually its own: when to ask for a replacement.
- Requires core `1.14.0`.

---

## [1.16.0] — 2026-08-12

### Removed — breaking
- **`nats_user`, `nats_password` and `enrollment_token` are gone from the config.**
  The server accepts a credentials file or nothing, so the first two could not
  connect. The token buys one enrollment and is refused ever after: it is an
  argument to `dooservice-agent enroll`, never a stored setting.

### Changed
- **The installer takes `--token` and `--orchestrator`** and calls
  `dooservice-agent enroll` between installing the unit and starting it. It no
  longer asks for NATS credentials — there are none to give — and writes none.
  Without a token it stays interactive as before.
- Requires core `1.13.0`.

### Fixed
- **1.15.0 claimed the installer did all of the above. It did not.** None of those
  edits reached `install.sh`, and the release went out describing behaviour that
  was not in it. The installer in this release is the one that release described.
- **`dooservice-agent enroll` was still broken.** 1.15.0 said it was fixed; the
  command was still calling a name that no longer existed and would have raised on
  every run. It is fixed and exercised here.

---

## [1.15.0] — 2026-08-12

Enrolling is a one-off act during install, not something the daemon redoes on
every boot. Moving it there left the old path behind; this removes it.

### Changed
- **The installer claims the server.** `install.sh` takes `--token` and
  `--orchestrator`, and calls `dooservice-agent enroll` between installing the unit
  and starting it. The token is never written anywhere: it buys one enrollment, is
  refused ever after, and what the agent keeps is the NATS identity it gets back.
  Without a token the installer is interactive exactly as before.
- **The installer no longer asks for NATS credentials when enrolling.** There are
  none to give — an enrolled server is issued its own.
- `AgentEnrollment` is replaced by `claim()`, which the `enroll` command drives.
  Unlike the daemon path it raises rather than starting unclaimed: it runs in front
  of someone who can read the reason and retry.

### Fixed
- **`dooservice-agent enroll` was broken in 1.14.0.** `EnrollmentClient.enroll()`
  began returning `Enrolled` and the command still treated it as the claim alone. It
  had no test, so 28 of them stayed green over a command that raised on every run;
  the path is covered now.
- `agent.example.toml` documented `nats_user`, `nats_password` and an
  `enrollment_token` the agent spent at startup. None of that had been true since
  1.13.0 — following the example produced an agent that could not connect.

### Removed
- The daemon no longer enrols at startup.

---

## [1.14.0] — 2026-08-12

### Added
- **The credential that comes with the claim.** `POST /agents/enroll` now answers with
  a NATS identity, and the agent stores it before recording the enrollment. Under
  operator mode this is the only chance a fresh server has to receive one: without a
  credential it cannot reach NATS, NATS is where every later one arrives, and the
  one-time token that would fetch another is already spent. Ordering matters — an
  enrollment recorded without the credential leaves an agent that believes it is
  claimed and can never connect.
- Requires an orchestrator that serves `nats_creds` on enrollment (8.5.0). Older ones
  simply omit the field and the agent behaves as before.

### Changed
- `EnrollmentClient.enroll()` returns `Enrolled` — the claim plus the credential —
  rather than the claim alone.
- The private-write helper is shared between enrollment and renewal instead of
  duplicated: create the file already private, then swap it into place.

---

## [1.13.1] — 2026-08-12

### Fixed
- **The binary could not use its credentials.** `nats-py` imports `nkeys` lazily, only
  when connecting with a credentials file, so PyInstaller never saw it and nothing
  declared it. The binary built and started fine and then died at connect with
  `No module named 'nkeys'` — on a server where nothing can be installed. `nkeys` is now
  declared by `dooservice-transport` (core 1.12.1) and listed in the spec's
  `hiddenimports`.

---

## [1.13.0] — 2026-08-11

### Added
- **Credential rescue on startup.** If the NATS credentials on disk are spent — or
  within a day of it — the agent asks the orchestrator for replacements over HTTPS
  before connecting. Renewals normally arrive over NATS weeks ahead of expiry, so this
  is for the agent that was powered off through every window: it cannot use NATS to
  ask, because its credentials are exactly what NATS is refusing. The lapsed
  credential authenticates the request; the private seed never leaves the machine,
  only the JWT half is sent. A failure is never fatal and leaves the existing file
  untouched, which may still have hours on it.

## [1.12.0] — 2026-08-11

### Added
- **`dedicated` config flag.** Set it on a server the customer owns. Such an agent
  takes only the work addressed to it: the region inbox is a queue shared by every
  agent in that region, so joining it would mean consuming other tenants' jobs. Under
  operator mode the agent's own credentials deny that subject outright — the flag keeps
  it from asking for something it will be refused, and must agree with what the
  orchestrator issued. Defaults to `false`, so nothing changes for the existing fleet.

### Changed
- **The daemon prefers issued credentials.** If a file exists at
  `{data_dir}/nats.creds` the agent connects with it and takes its own reply-inbox
  prefix; otherwise it uses the shared user and password exactly as before. The
  orchestrator delivers that file over NATS while the old credentials still work, so an
  agent picks its identity up on the next restart with nobody logging into the server.
- Updated `dooservice/core` to `1.12.0` — brings the `nats_credentials.set` job handler
  that stores the file, and `subjects.agent_inbox_prefix()`, which both sides derive the
  prefix from.

---

## [1.11.0] — 2026-08-11

### Changed
- Updated `dooservice/core` dependencies to `1.11.0` — picks up phase 1 of the NATS
  operator-mode migration: `auth_options()` in `dooservice-transport` plus the new
  `creds_path`, `inbox_prefix` and `dedicated` options on `AgentTransport`. Nothing
  changes for the agent yet; it still connects with the shared user and password until
  the server config and the orchestrator's `nats.mode` flip together.

---

## [1.10.0] — 2026-08-06

### Added
- **`dooservice-agent enroll`** and startup enrollment: exchanges a one-time token,
  issued by the owning organization in the dashboard, for ownership of this agent. The
  orchestrator leaves every newly seen agent `unclaimed` — a heartbeat proves an agent
  exists, never who owns it — and an unclaimed agent hosts no projects.
- `orchestrator_url` and `enrollment_token` in `agent.toml`; the installer asks for both
  and skips them on platform-run servers.
- `agent_id` in `agent.toml`. It still defaults to the OS hostname, but self-hosted
  servers should set it: two customers can easily both own an `ubuntu-server`, and the
  orchestrator refuses to hand one organization an agent id another already owns.
- `tests/` with the enrollment suite (this repo had no tests before).

### Changed
- The daemon enrolls before connecting to NATS, once, recording the result in
  `{data_dir}/enrollment.json` so a restart never replays a spent token. A failed or
  unreachable enrollment is logged and startup continues: an agent that exits instead
  would be a server nobody can reach to fix.

### Compatibility
- Nothing changes for agents this platform runs: leave `enrollment_token` empty and the
  agent behaves exactly as before.
- Requires an orchestrator that serves `POST /api/v2/agents/enroll`.

---

## [1.9.0] — 2026-06-21

### Changed
- Updated `dooservice/core` dependencies to `1.10.0` — picks up the `EnvProvisionArgs.base_workers` fix so new environments no longer provision with 0 Odoo workers

---

## [1.8.0] — 2026-06-20

### Changed
- Updated `dooservice/core` dependencies to `1.9.0` — picks up `EnvironmentConfig.auto_backup_enabled` and the `env.update_backup_policy` job

### Added
- `BackupScheduler.execute_backup()`: skips the scheduled daily backup when `environment.config.auto_backup_enabled` is `False`, so the orchestrator can disable automatic backups per plan without touching manual backups

---

## [1.7.1] — 2026-06-01

### Changed
- Updated `dooservice/core` dependencies to `1.8.1` — picks up the `/web/health` readiness check fix (prevents 404 on first load when re-creating an instance)

---

## [1.7.0] — 2026-06-01

### Changed
- Updated `dooservice/core` dependencies to `1.8.0` — picks up `EnvironmentService.wait_for_ssl()` and the new SSL readiness progress step in provision and clone job handlers

---

## [1.6.0] — 2026-05-26

### Added
- `secondary_domains: list[str]` support — agent reads `[sdk.proxy] secondary_domains` from config and passes it to `AgentTransport`, which includes it in every heartbeat so the orchestrator learns the full set of root domains served by this agent
- `agent.example.toml` documents the new `secondary_domains` field with an inline example
- Updated `dooservice/core` dependencies to `1.7.0`

---

## [1.5.0] — 2026-05-24

### Added
- `HeartbeatSender.collect_metrics()` now also reads `mem.used` and `mem.total` from `psutil.virtual_memory()` and sends them as `mem_used_gb` / `mem_total_gb` in every heartbeat
- Updated `dooservice-transport` dependency to `1.6.0`

---

## [1.4.0] — 2026-05-24

### Added
- `HeartbeatSender.collect_metrics()` now reads `cpu_percent`, `mem_percent`, `disk_used_gb`, `disk_total_gb` via `psutil` and includes them in every heartbeat
- Updated `dooservice/core` dependency to `1.5.0` — requires `AgentHeartbeat` with the 4 new resource fields

---

## [1.3.1] — 2026-05-24

### Fixed
- Updated `dooservice/core` dependency to `1.4.0` — binary now bundles `BackupRepository.get_latest()` and the updated `AgentTransport.send_heartbeat()` signature required by `HeartbeatSender`

---

## [1.3.0] — 2026-05-23

### Added
- `HeartbeatSender` class: replaces standalone `send_heartbeats` function — encapsulates process uptime tracking (`time.monotonic`) and backup status collection before every heartbeat publish
- Heartbeat now includes `uptime_seconds`, `last_backup_at`, `last_backup_ok` — orchestrator persists and exposes these for the admin health drill-down
- Updated `dooservice/core` dependency to `1.4.0`

---

## [1.2.0] — 2026-05-22

### Added
- Agent heartbeat now includes `base_domain` so the orchestrator can construct environment URLs per agent
- Updated `dooservice/core` dependency to `1.3.0`

---

## [1.1.2] — 2026-05-22

### Fixed
- Capture container now starts in release mode (`GIN_MODE=release`)
- Updated `dooservice/core` dependency to `1.2.2`

---

## [1.1.1] — 2026-05-22

### Fixed
- `--help` and `--version` now show the correct version instead of `0.0.0`

---

## [1.1.1] — 2026-05-22

### Fixed
- Capture container now creates correctly on `bootstrap start` / `bootstrap rebuild`
- Updated `dooservice/core` dependency to `1.2.1`

---

## [1.1.0] — 2026-05-22

### Added
- Bootstrap now starts a **Capture** container (`ghcr.io/bluewave-labs/capture:latest`) as part of `bootstrap start`
- Capture domain is `{hostname}.{base_domain}` — unique per agent server, avoiding conflicts across multi-agent setups
- DNS A record for the capture domain is created automatically in Cloudflare on `bootstrap start`
- `bootstrap status` table now includes the capture service row with its domain
- `agent.toml` template and `agent.example.toml` include `capture_api_secret` and `capture_hostname` fields

### Changed
- Updated `dooservice/core` dependency to `1.2.0`

---

## [1.0.1] — 2026-05-22

### Changed
- Updated `dooservice/core` dependency to `1.1.0`
- Odoo containers now enforce swap disabled (`memswap_limit = mem_limit`) and CPU shares proportional to worker count via `OdooResourceLimits`
- Memory cap rounds up to the nearest GB instead of raw MB

---

## [1.0.0] — 2026-05-22

### Added
- **Backup scheduler**: daily automatic backups at 03:00 per-environment timezone for production environments only
  - Per-environment asyncio lock prevents concurrent scheduled + manual backup collisions
  - Up to `max_concurrent_backups` (default 3) backups in parallel across all environments
  - Previous day's backup file deleted (S3 or local) before creating the new one
  - DB records marked `DROPPED`, never deleted — permanent audit history
  - Invalid timezone strings fall back to UTC with a warning instead of crashing the agent
  - Graceful shutdown: waits up to 120 s for in-flight backups before releasing DB connections
  - Auto-unregisters environments that transition out of ACTIVE/PRODUCTION on the next cron fire
- **Interactive installer** (`install.sh`): one-command VPS setup with auto-detected Postgres/PgDog settings based on server RAM and CPU cores
- **Bootstrap CLI** (`bootstrap configure|start|stop|rebuild|status`): full infrastructure stack management
- **Proxy configuration** moved to `bootstrap configure` — single entry point for VPS setup
- Config auto-created from bundled template if no `agent.toml` is found at startup
- Standalone binary distribution via PyInstaller + GitHub Releases

### Changed
- CLI binary renamed from `doos-agent` to `dooservice-agent`
- Config env var renamed from `DOOS_AGENT_CONFIG` to `DOOSERVICE_AGENT_CONFIG`
- Default data directory: `~/.local/share/dooservice` → `/var/lib/dooservice`
- Repository split: shared packages moved to `dooservice/core`; agent repo now contains only the daemon

### Fixed
- Silent backup failures: exceptions are now logged with full context and the backup record is marked `FAILED` in DB
- Archived/deleted environments: scheduler auto-unregisters jobs on the next cron fire instead of attempting backup
- `asyncio.create_task` references now stored to prevent garbage collection before completion
