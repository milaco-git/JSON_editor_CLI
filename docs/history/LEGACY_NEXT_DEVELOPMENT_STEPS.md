# Prossimi passi

1. Trasferire il contesto nel nuovo progetto ChatGPT; non modificare il progetto XF. Verificare che siano disponibili la V6 e la documentazione.
2. Sul PC Windows estrarre la V6 in directory separata; se necessario portare ModelsLib e json_editor_settings.json della propria V5 dopo backup. Se si usa già una V6 modificata, conservarla e fornirla come baseline reale.
3. Verificare `python -m tkinter`, `python json_editor.py --version`, `python json_editor.py --file examples/settings.json --expand-all` e `python json_editor.py --help`.
4. Collaudare GUI: File/menu nodi, Manage Models (percorsi e import_path), inserimento da modello, modifica valore con spunta rossa, ritorno al valore iniziale, restore, rename/move/duplicate, Undo/Redo, Save/Save As e riapertura (reset sessione), Model/Modified indipendenti da Valid, tema Light/Dark dopo riavvio, copia ricorsiva.
5. CLI: `--list-models`, `--model-library-info`, `--get-setting appearance.theme`, `--set-setting appearance.theme light`, `--validate-model-library`, `--file examples/settings.json --print-node /build`; prove di clipboard e quoting su PowerShell. Usare copie di file per operazioni modificanti e ripristinare il tema desiderato.
6. Raccogliere esiti e richieste V7. Nessun nuovo requisito V7 è stato ancora approvato. Definire ogni nuova modifica numerata, poi implementare su branch/copia separata quando richiesto.
7. Opzionale, da concordare: creare repository Git dedicato (baseline V6 e tag), gestione release e licenza. XF potrà integrare il tool mediante CLI/API senza legare il suo sviluppo.

Non introdurre Drag & Drop, sidecar o altri tipi JSON non standard per iniziativa autonoma.
