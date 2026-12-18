from pathlib import Path
import sys
from typing import Optional

import click
import pandas as pd

from metrics.jaccard_similarity import score


@click.command()
@click.option("--submission", required=True,
              type=click.Path(exists=True, dir_okay=False, readable=True, path_type=Path),
              help="CSV delle risposte da confrontare.")
@click.option("--row-id-column", default="row_id", show_default=True,
              help="Colonna usata per associare le risposte alle domande.")
@click.option("--solution", default=None,
              type=click.Path(exists=True, dir_okay=False, readable=True, path_type=Path),
              help="CSV di riferimento. Default: Dataset/ground_truth/ground_truth_mapped.csv.")
def main(submission: Path, row_id_column: str, solution: Optional[Path]) -> None:
    """Confronta le risposte consegnate senza eseguire la soluzione GenAI."""
    solution_path = solution or (
        Path(__file__).resolve().parents[1] / "Dataset" / "ground_truth" / "ground_truth_mapped.csv"
    )
    try:
        # Evita di perdere zeri iniziali o interpretare stringhe vuote come numeri.
        solution_df = pd.read_csv(solution_path, dtype=str, keep_default_na=False)
        submission_df = pd.read_csv(submission, dtype=str, keep_default_na=False)
        value = score(solution_df, submission_df, row_id_column)
    except (ValueError, OSError, pd.errors.ParserError) as error:
        click.echo(f"Invalid submission or reference: {error}", err=True)
        sys.exit(1)
    click.echo(f"Jaccard similarity score: {value:.4f}")


if __name__ == "__main__":
    main()
