# Registro consolidato requisiti V1–V6

Ricostruzione dalla conversazione e dai report originali. Gli ID sono quelli usati nelle revisioni; le descrizioni sono normalizzate alla terminologia Model della V5. Lo stato «Rilasciato» indica che la funzionalità è compresa nello scope dichiarato del pacchetto, non una certificazione di collaudo Windows o una verifica indipendente di ogni dettaglio. Le scelte più recenti prevalgono. V1 e V3 non avevano un registro numerato completo nella conversazione: sono riportate per gruppi, senza inventare ID storici. Non risultano requisiti V7 approvati.

## V1 — requisiti iniziali
- Editor generico indipendente da XF; caricamento/creazione JSON da qualsiasi path, GUI avviabile da CLI e operazioni headless.
- TreeView, editor di valori e tipi, oggetti/array annidati, preview JSON, salvataggio, validazione, Undo/Redo, Light/Dark, icone, tooltip, pannelli ridimensionabili.
- Tipi aggiuntivi path, enum, multi-select, array_path, array_string, array_int e sidecar: **superati/ritirati in V2**. Non reintrodurre.

## V3 — correzioni dei menu e modelli
- Menu interni al posto dei popup problematici; File New/Open/Close/Save/Save As/Reload/Exit; icone, tastiera e tooltip/status. Eliminare Save/Save As duplicati dalla toolbar.
- Actions ⋯ e tasto destro su root e nodi: edit/add/rename/duplicate/move/delete dove applicabili, copia JSON Pointer e operazioni modelli.
- About: informazioni pacchetto/versione/Python/Tk/OS/documentazione; --version.
- Libreria di più modelli temporanea con modello attivo: superata da V4 e V5; nessun modello attivo globale e archivio permanente.

## Requisiti numerati

### V2

| ID | Requisito | Stato consolidato |
|---|---|---|
| JSON-V2-001 | Eliminare tipi logici proprietari | Rilasciato |
| JSON-V2-002 | Eliminare dipendenza da metadati; ignorare sidecar V1 | Rilasciato |
| JSON-V2-003 | Nome della proprietà sempre visibile nell'editor | Rilasciato |
| JSON-V2-004 | Stile VS Code | Rilasciato |
| JSON-V2-005 | Font coerenti con VS Code | Rilasciato |
| JSON-V2-006 | Menu a discesa coerenti con tema | Rilasciato |
| JSON-V2-007 | Spunte sulle opzioni selezionabili | Rilasciato |
| JSON-V2-008 | Tooltip inglesi | Rilasciato |
| JSON-V2-009 | Light/Dark | Rilasciato |
| JSON-V2-010 | Array eterogenei e array di oggetti | Rilasciato |
| JSON-V2-011 | Caricamento di modelli JSON (storicamente template) | Rilasciato |
| JSON-V2-012 | Salvataggio di nodi come modello | Rilasciato |
| JSON-V2-013 | Modelli utilizzabili da CLI | Rilasciato |
| JSON-V2-014 | Syntax highlighting | Rilasciato |
| JSON-V2-015 | Numerazione righe | Rilasciato |
| JSON-V2-016 | Persistenza preferenze grafiche | Rilasciato |

### V4

| ID | Requisito | Stato consolidato |
|---|---|---|
| JSON-V4-001 | Esempi di sintassi Go to JSON Pointer | Rilasciato |
| JSON-V4-002 | Esempi dinamici dal documento | Rilasciato |
| JSON-V4-003 | Eliminare active model (storicamente template) | Rilasciato |
| JSON-V4-004 | Menu Models con sola gestione libreria | Rilasciato |
| JSON-V4-005 | Caricare modelli da Manage Models | Rilasciato |
| JSON-V4-006 | File New from Model | Rilasciato |
| JSON-V4-007 | Errore se nessun modello disponibile | Rilasciato |
| JSON-V4-008 | Selezione modello al momento dell'uso | Rilasciato |
| JSON-V4-009 | Eliminare pulsanti operativi duplicati | Rilasciato |
| JSON-V4-010 | Operazioni modello nei menu nodi/root | Rilasciato |
| JSON-V4-011 | Colonna Valid | Rilasciato |
| JSON-V4-012 | Aggiornamento automatico della validazione | Rilasciato |
| JSON-V4-013 | Propagazione gerarchica validazione | Rilasciato |
| JSON-V4-014 | Validazione del sottoalbero | Rilasciato |
| JSON-V4-015 | Caricamento multiplo modelli | Rilasciato |
| JSON-V4-016 | Accesso a Manage Models dal messaggio di errore | Rilasciato |

### V5

| ID | Requisito | Stato consolidato |
|---|---|---|
| JSON-V5-001 | Copy nella JSON Preview | Rilasciato |
| JSON-V5-002 | Menu contestuale Copy text nella Preview | Rilasciato |
| JSON-V5-003 | Copy text nei menu nodi | Rilasciato |
| JSON-V5-004 | Copia ricorsiva discendenti | Rilasciato |
| JSON-V5-005 | Copia selezione testuale preview | Rilasciato |
| JSON-V5-006 | Copia nodi come JSON valido | Rilasciato |
| JSON-V5-007 | Tools Copy text intero documento in memoria | Rilasciato |
| JSON-V5-008 | File Add to Model Library | Rilasciato |
| JSON-V5-009 | Verificare salvataggio prima dell'inserimento | Rilasciato |
| JSON-V5-010 | Dialogo Save and Add | Rilasciato |
| JSON-V5-011 | Gestione duplicati | Rilasciato |
| JSON-V5-012 | Coerenza documento in memoria e file su disco | Rilasciato |
| JSON-V5-013 | Cartella libreria nella root (inizialmente TemplatesLib, ora ModelsLib) | Rilasciato con specifica aggiornata |
| JSON-V5-014 | Registro permanente libreria | Rilasciato |
| JSON-V5-015 | Caricamento automatico all'avvio | Rilasciato |
| JSON-V5-016 | Percorso libreria configurabile | Rilasciato |
| JSON-V5-017 | Menu Settings | Rilasciato |
| JSON-V5-018 | Salvataggio automatico registro | Rilasciato |
| JSON-V5-019 | Percorsi relativi e assoluti per import/config; archivi relativi interni | Rilasciato con specifica aggiornata |
| JSON-V5-020 | Gestione modelli mancanti o non validi | Rilasciato |
| JSON-V5-021 | Salvataggio atomico registro | Rilasciato |
| JSON-V5-022 | CLI per libreria | Rilasciato |
| JSON-V5-023 | Reload e Validate in Manage Models | Rilasciato |
| JSON-V5-024 | Rilettura e validazione del modello archiviato modificato esternamente | Rilasciato con specifica aggiornata |
| JSON-V5-025 | Copia fisica automatica dei modelli importati | Rilasciato |
| JSON-V5-026 | Indipendenza dal file sorgente originale | Rilasciato |
| JSON-V5-027 | Riferimenti interni relativi alla libreria | Rilasciato |
| JSON-V5-028 | Conflitti nomi file (sostituisci/rinomina/annulla) | Rilasciato |
| JSON-V5-029 | Informazioni di provenienza importazione (ora import_path) | Rilasciato con specifica aggiornata |
| JSON-V5-030 | Menu contestuale modelli | Rilasciato |
| JSON-V5-031 | Distinguere Unregister e Delete | Rilasciato |
| JSON-V5-032 | Esportare singolo modello | Rilasciato |
| JSON-V5-033 | Configurare directory e registro separatamente | Rilasciato |
| JSON-V5-034 | Protezione copia su se stesso | Rilasciato |
| JSON-V5-035 | Aggiornamento coerente archivio e registro (rollback ordinario) | Rilasciato; non crash-proof multi-file |
| JSON-V5-036 | Rinomina globale Template → Model | Rilasciato |
| JSON-V5-037 | Directory ModelsLib | Rilasciato |
| JSON-V5-038 | Registro models_library.json | Rilasciato |
| JSON-V5-039 | Menu, finestre, tooltip, messaggi con Model | Rilasciato |
| JSON-V5-040 | CLI con Model | Rilasciato |
| JSON-V5-041 | Simboli Python, documentazione e test aggiornati | Rilasciato |
| JSON-V5-042 | Alias CLI storici per compatibilità | Rilasciato |
| JSON-V5-043 | Migrazione impostazioni legacy, secondo scope README V6 | Rilasciato con specifica aggiornata |
| JSON-V5-044 | Copertura CLI funzioni applicative | Rilasciato |
| JSON-V5-045 | Gestione libreria da CLI | Rilasciato |
| JSON-V5-046 | Headless, stdout, stderr, exit code | Rilasciato |
| JSON-V5-047 | Test comandi CLI | Rilasciato |
| JSON-V5-048 | Documentazione CLI | Rilasciato |
| JSON-V5-049 | Modulo json_cli.py separato | Rilasciato |
| JSON-V5-050 | Gestione impostazioni da CLI | Rilasciato |

### V6

| ID | Requisito | Stato consolidato |
|---|---|---|
| JSON-V6-001 | Path effettivo Model Library | Rilasciato |
| JSON-V6-002 | Path registro | Rilasciato |
| JSON-V6-003 | Rinomina source_path → import_path | Rilasciato |
| JSON-V6-004 | Colonna Import Path in Manage JSON Models | Rilasciato |
| JSON-V6-005 | Migrazione registry V5 | Rilasciato |
| JSON-V6-006 | Colonna Model | Rilasciato |
| JSON-V6-007 | Colonna Model Path | Rilasciato |
| JSON-V6-008 | Propagazione origine ai discendenti | Rilasciato |
| JSON-V6-009 | Gestione origine durante editing | Rilasciato |
| JSON-V6-010 | Visibilità nuove colonne nel menu View | Rilasciato |
| JSON-V6-011 | Show Model Information (anche Explorer, se disponibile) | Rilasciato |
| JSON-V6-012 | Copy Model Path | Rilasciato |
| JSON-V6-013 | Clear Model Reference | Rilasciato |
| JSON-V6-014 | Informazioni Model esclusivamente RAM/sessione | Rilasciato |
| JSON-V6-015 | Nessun file aggiuntivo di metadati | Rilasciato |
| JSON-V6-016 | Reset riferimenti all'apertura/ricaricamento/chiusura | Rilasciato |
| JSON-V6-017 | Conservazione riferimenti durante Save/Save As | Rilasciato |
| JSON-V6-018 | Riferimenti coerenti con Undo/Redo | Rilasciato |
| JSON-V6-019 | Colonna Modified con spunta rossa | Rilasciato |
| JSON-V6-020 | Valore originale in memoria | Rilasciato |
| JSON-V6-021 | Confronto automatico con originale | Rilasciato |
| JSON-V6-022 | Aggiornamento Modified dopo Undo/Redo | Rilasciato |
| JSON-V6-023 | Show Original Value | Rilasciato |
| JSON-V6-024 | Restore Original Value | Rilasciato |
| JSON-V6-025 | Visibilità Modified da View | Rilasciato |
| JSON-V6-026 | Spunte conservate durante Save/Save As | Rilasciato |
| JSON-V6-027 | Distinguere modifica contenitore da modifica discendenti | Rilasciato |
| JSON-V6-028 | Drag & Drop documenti | ANNULLATO — non implementare |
| JSON-V6-029 | Protezione dirty nel flusso Drag & Drop | ANNULLATO — non implementare |
| JSON-V6-030 | Validazione preventiva file trascinato | ANNULLATO — non implementare |
| JSON-V6-031 | Evidenziazione drop area | ANNULLATO — non implementare |
| JSON-V6-032 | Gestione drop multiplo/non valido | ANNULLATO — non implementare |
| JSON-V6-033 | Logica apertura condivisa per drop | ANNULLATO — non implementare |
| JSON-V6-034 | Drag & Drop multipiattaforma | ANNULLATO — non implementare |
| JSON-V6-035 | Tema grafico salvato permanentemente | Rilasciato |
| JSON-V6-036 | Ripristino automatico tema all'avvio | Rilasciato |
| JSON-V6-037 | Salvataggio immediato al cambio tema | Rilasciato |
| JSON-V6-038 | CLI lettura/scrittura tema | Rilasciato |
| JSON-V6-039 | Override CLI temporaneo | Rilasciato |

## Vincoli trasversali e chiarimenti finali
- Tutti i V5-001–012 e V5-044–050 esplicitamente approvati dall'utente. Il rilascio V5 include anche le altre proposte del registro; la soluzione reference-only è stata esplicitamente sostituita da copie fisiche. Non creare una seconda libreria Template.
- Tutti i V6-001–027 e V6-035–039 approvati; V6-028–034 ritirati espressamente. V6-014/015 sostituiscono le prime proposte di sidecar/CLI provenance persistente. Nessuna persistenza per Model/Modified. La CLI può mostrare info nella singola invocazione (V6 `--session-info`).
- L'archivio V6 contiene solo i dati della baseline distribuita. Le preferenze, modelli e file locali dell'utente non sono stati acquisiti.
- `import_path` riguarda l'origine della copia del modello; Model Path riguarda il file archiviato effettivamente utilizzato nella sessione. Non confonderli.
- La specifica esatta di ogni comando è nella documentazione originale `reference/CLI_REFERENCE.md` e nell'help della baseline. In caso di differenza tra una proposta storica e il comportamento implementato, non inventare: verificare sorgente e test, poi concordare l'eventuale modifica.
