# Storia dello sviluppo — V1–V6

Sintesi della conversazione di progetto e dei pacchetti distribuiti, non trascrizione integrale. La V6 è l'unica baseline attiva; i dettagli delle versioni precedenti hanno valore storico. Tutti gli ZIP originali sono conservati nel pacchetto.

| Revisione | Evoluzione e motivazione | Stato noto |
|---|---|---|
| V1 | Editor standalone Python/Tkinter, GUI e CLI. TreeView Property/Type/Value, editor specifici, preview, Undo/Redo, Light/Dark, icone. Introdotti tipi logici path/enum/multi-select/array_path/array_string/array_int e sidecar `.meta.json`. | Distribuita; la successiva revisione elimina tali tipi. |
| V2 | Ritorno a JSON standard: nessun tipo proprietario o sidecar richiesto; array eterogenei/oggetti; nome proprietà sempre visibile. Stile VS Code, menu personalizzati, spunte, tooltip, syntax highlighting, line numbers, template JSON, CLI template. | Distribuita; utente segnala menu non funzionanti. |
| V3 | Sostituzione popup/focus problematici con menu interni. File completo, Save/Save As rimossi dalla toolbar, Actions ⋯ e menu tasto destro sui nodi/root, icone e About. Libreria temporanea multi-template con selezione attiva; test click reali Linux. | Distribuita; successive richieste semplificano i template. |
| V4 | Eliminato active template; scelta al momento dell'uso, Manage Templates unico nel menu, File New from Template, gestione modelli dai nodi. Toolbar ripulita. Valid per nodo, validazione gerarchica, Go to JSON Pointer con esempi dinamici. | Distribuita come baseline per V5. |
| V5 | Copy nelle preview/Tools/nodi; ricorsione, testo selezionato, JSON valido. File Add to Model Library con salvataggio/validazione/conflitti. Libreria fisica permanente, configurabile, copia dei file, registro, importazioni automatiche all'avvio. Rinomina Template → Model. CLI estesa, impostazioni, documentazione, test. | Utente: «Funziona tuto». Baseline sostituita da V6. |
| V6 | Percorsi effettivi libreria e registro, Import Path e migrazione source_path; Model/Model Path e Modified in RAM, valori originali, restore e Undo/Redo, tema persistente nel settings. | Distribuita per prove. Nessun Drag & Drop, nessun sidecar. |

## Decisioni importanti nel corso delle revisioni
- V1: lo strumento nasce come componente possibile del Manager XF ma è voluto autonomo. Non richiede root XF.
- V2: i tipi logici XF non appartengono all'editor generico. Rimuovere dipendenza da metadati. Non reintrodurli in una versione successiva per comodità applicativa.
- V3: i menu non funzionavano sul PC dell'utente. La revisione ha corretto l'architettura dei menu; i test GUI devono esercitare click reali oltre a invocazioni programmatiche.
- V4: scegliere il modello al momento dell'uso, non un unico template attivo; Valid per nodo e istruzioni di JSON Pointer; nessun controllo duplicato inutile.
- V5: prima proposta libreria di soli riferimenti esterni, poi esplicitamente sostituita con archivio di copie fisiche. Prima denominazione TemplatesLib sostituita da ModelsLib. Tutti i requisiti V5-001–050 incorporati nel rilascio dichiarato; alcuni erano proposte accorpate nella realizzazione. CLI deve rimanere utilizzabile da terminale, non solo launcher GUI.
- V6: tracciabilità di Model e Modified soltanto in memoria nella sessione attuale, esplicitamente no file di provenienza. Modified non è Valid né dirty. Drag & Drop richiesto inizialmente poi annullato. Tema persistente approvato. Le regole di sessione e salvataggio della V6 prevalgono su qualsiasi ipotesi precedente.

## Archivio originale
V1–V5 in history/releases; V6 in baseline. I report storici all'interno degli ZIP sono da leggere nel contesto della relativa revisione. Non usare dati o screenshot precedenti come prova del comportamento corrente.
