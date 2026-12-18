# Decisioni architetturali da preservare

| Decisione | Regola attuale | Motivo |
|---|---|---|
| Autonomia | Nessuna dipendenza da XF, IDE o root di altri progetti. | Tool riutilizzabile esternamente. |
| Standard JSON | Tipi nativi, array eterogenei, nessuna proprietà applicativa aggiuntiva. | Interoperabilità. |
| GUI e CLI | Servizi condivisi e import GUI solo quando richiesto. | Automazione e comportamento coerente. |
| UI | VS Code-like Dark/Light, icone, tooltip EN, menu contestuali e spunte. | Usabilità e coerenza. |
| Modelli | Archivio fisico autonomo, ModelsLib, indice relativo, import_path informativo. | Persistenza e portabilità senza sorgenti esterni. |
| Selezione modello | Al momento dell'operazione, nessun active model. | Disponibilità contemporanea di tutti i modelli. |
| Sicurezza salvataggi | Conferme per dirty e overwrite; file atomici, lock cooperativo, rollback ordinario, no cancellazione sorgenti esterni. | Riduzione perdita dati. |
| Sessione | Model/Model Path/Modified e riferimenti originali in RAM, Undo/Redo con dati. | Supporto all'editing senza contaminare JSON. |
| Valid | Conformità JSON, non regole applicative; distinto da Modified. | Editor universale. |
| Tema | Persistente via appearance.theme; override CLI temporaneo. | Ripristino UX. |
| Drag & Drop | Esplicitamente annullato; non implementare senza nuova approvazione. | Scelta utente. |

## Semantica delle copie
Preview Copy e Tools Copy text: intero JSON in memoria, inclusi cambi non salvati; preview click destro o Ctrl+C: selezione se presente, altrimenti intero documento; root valore intero; nodo con chiave object avvolto in oggetto valido; elemento array solo suo valore, ricorsivamente. No righe numerate o wrap visuale nella serializzazione. Copy JSON Pointer separato. Copy Model Path solo informazione di sessione.

## Semantica delle modifiche
L'originale è il valore a apertura o inizializzazione del nodo, non l'ultimo salvataggio. La spunta rossa si spegne tornando al riferimento. Restore agisce sul riferimento RAM, non ricarica il modello dal disco. I modelli non sono link live. Modifica strutturale di contenitore distinta da modifica figlio; inserimento puro da modello non è modifica manuale del padre. Save conserva la sessione; close/open/reload la eliminano. Nessun file `*.models.json` o `*.meta.json` prodotto per il documento. I vecchi sidecar V1 restano ignorati.

## Compatibilità
Il registro V5 `source_path` viene migrato a `import_path`; il valore è informativo. I modelli senza origine nota mostrano campo vuoto. Registry version 1 invariata. Precedenti argomenti CLI `--template`, `--append-template`, `--insert-template`, `--replace-template`, `--export-template` accettati come alias; non reintrodurre la terminologia nella GUI. Leggere le istruzioni della baseline per migrazione della libreria utente.
