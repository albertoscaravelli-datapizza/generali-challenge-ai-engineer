# Challenge AI Engineer Generali

Versione di lavoro Generali per revisione interna. Il caso di studio usa nomi fittizi e non rappresenta indicazioni alimentari o normative reali.

## Obiettivo

Realizza un prototipo GenAI capace di rispondere a domande in linguaggio naturale su una raccolta di documenti. Il caso di studio riguarda ristoranti, piatti, ingredienti, tecniche di preparazione e requisiti di certificazione in un dominio fittizio.

Il prototipo deve recuperare le informazioni pertinenti e restituire l'insieme dei piatti che soddisfa ciascuna domanda. Puoi scegliere l'architettura che ritieni adatta, spiegandone motivazioni, compromessi e limiti. Documenta un miglioramento della soluzione e come ne hai controllato l'effetto rispetto alla versione iniziale.

La finestra prevista per la prova è di quattro ore, secondo il formato del pilota. Istruzioni di accesso, orari, strumenti disponibili e modalità di consegna devono essere confermati nella comunicazione ufficiale.

## Setup

Il progetto richiede Python 3.9 o successivo. Puoi installare le dipendenze con `uv sync` e usare `uv run python src/evaluation.py --submission percorso/risposte.csv`. Non sono richieste chiavi API per calcolare la metrica sulle risposte già prodotte.

## Materiali disponibili

- [Dataset/domande.csv](Dataset/domande.csv): 100 domande, raggruppate per difficoltà. Il loro ID è la posizione originale, a partire da 1; non modificare l'ordine dei record di riferimento.
- [Menu](Dataset/knowledge_base/menu/): 30 documenti PDF, con descrizioni, piatti, ingredienti e tecniche. Il mapping distribuito contiene 287 nomi di piatti associati a ID univoci; non assumere un totale di 300 piatti distinti.
- [Manuale di Cucina](Dataset/knowledge_base/misc/Manuale%20di%20Cucina.pdf): tecniche, certificazioni e ordini professionali.
- [Codice Galattico](Dataset/knowledge_base/codice_galattico/Codice%20Galattico.pdf): regole e vincoli quantitativi del dominio fittizio.
- [Distanze.csv](Dataset/knowledge_base/misc/Distanze.csv): matrice delle distanze tra le località del dominio.
- [Blog post](Dataset/knowledge_base/blogpost/): informazioni supplementari in HTML.
- [Mapping dei piatti](Dataset/ground_truth/dish_mapping.json): associa i nomi agli ID da usare nel CSV di risposta.
- [Risposte di riferimento](Dataset/ground_truth/ground_truth_mapped.csv): utilizzabili per valutare il prototipo, separatamente dal processo di generazione.

## Perimetro e difficoltà

Le 48 domande Easy richiedono soprattutto informazioni su ingredienti e tecniche presenti nei menu. Le 28 Medium aggiungono località e licenze. Le 18 Hard richiedono relazioni tra più fonti, per esempio distanze, tecniche e livelli di certificazione. Le 6 Impossible richiedono dettagli e vincoli più articolati nei documenti normativi e negli articoli.

Una soluzione corretta sulle domande Easy è già un risultato utile. Dichiara il perimetro affrontato e usa il tempo per verificare e migliorare la soluzione. Non sono richieste architetture complesse per il solo fatto di adottarle.

## Risposte ed evaluation

Produci un CSV con colonne `row_id` e `result`. `row_id` identifica la domanda nella numerazione originale 1–100. `result` contiene gli ID dei piatti restituiti, separati da virgola. Il mapping può contenere anche il valore 0: è un ID valido.

```csv
row_id,result
1,"23,122"
2,"12"
```

Questi valori illustrano soltanto il formato e non sono risposte alle prime due domande del dataset. Il file finale deve includere tutti gli ID domanda. Per una domanda non affrontata usa una cella `result` vuota: viene valutata come insieme vuoto e vale zero quando la risposta attesa non è vuota. Il report deve distinguere la copertura dichiarata dalla correttezza sul campione affrontato.

La Jaccard Similarity confronta l'insieme degli ID restituiti con quello degli ID attesi per ciascuna domanda. Lo score è la media sulle domande moltiplicata per 100. Le risposte vengono associate tramite `row_id`; l'ordine del CSV consegnato non influisce sul confronto.

```bash
python src/evaluation.py --submission percorso/risposte.csv
```

Il percorso predefinito della soluzione viene risolto rispetto al progetto, anche avviando il comando da un'altra directory. Per un riferimento diverso si può usare `--solution percorso/riferimento.csv`.

Il file di riferimento contiene le etichette Public e Private, ma tutte le risposte sono disponibili nel pacchetto. Queste etichette non costituiscono un insieme di test segreto. Non usare le risposte attese per generare gli output: devono restare separate dalla pipeline GenAI. Il mapping dei nomi agli ID serve soltanto a codificare i risultati individuati.

Jaccard misura la correttezza delle risposte e non coincide con il voto complessivo della prova. Il report deve dichiarare campione, copertura, condizioni di confronto, eventuali errori e limiti verificati.

## Deliverable

1. Codice sorgente con dipendenze, configurazione e istruzioni riproducibili per ingestione e interrogazione. Non includere credenziali reali.
2. CSV delle risposte prodotte, con indicazione della versione o del commit corrispondente.
3. README sulle scelte, sul perimetro affrontato e sui limiti; risultati del confronto tra versione iniziale e miglioramento, nei limiti verificati.
4. Documento `USO_AI.md`: strumenti utilizzati, attività delegate, almeno un esempio concreto di suggerimento accettato, modificato o scartato e controlli effettuati. Se non hai utilizzato assistenti AI, dichiaralo. Distingui l'assistente di sviluppo dai modelli integrati nella soluzione. La chat completa non è obbligatoria.

Il valutatore esaminerà il codice e gli artefatti consegnati senza dover rieseguire la soluzione per ottenere le risposte. Rendi riconoscibile ciò che hai realmente eseguito e ciò che rimane un'ipotesi o un'estensione futura.

## Valutazione della prova

La struttura di riferimento prevede sei categorie: esecuzione della consegna, qualità tecnica, codice ed evolvibilità, robustezza, validazione e uso consapevole dell'AI. I descrittori e le regole definitive saranno quelli approvati e associati alla prova nel portale. Il confronto quantitativo delle risposte supporta la valutazione tecnica; non determina automaticamente un esito sulla persona.

Lo schema [Distanze tra località](Dataset/knowledge_base/misc/schema_localita.svg) rappresenta la stessa matrice del CSV e non una mappa geografica o in scala.
