from pathlib import Path
import sys
from typing import Optional

import click
import pandas as pd

from metrics.jaccard_similarity import score


@click.command()
@click.option("--submission", required=True,
              type=click.Path(exists=True, dir_okay=False, readable=True, path_type=Path),
              help="Answer CSV to compare.")
@click.option("--row-id-column", default="row_id", show_default=True,
              help="Column used to match answers to questions.")
@click.option("--solution", default=None,
              type=click.Path(exists=True, dir_okay=False, readable=True, path_type=Path),
              help="Reference CSV. Default: Dataset/ground_truth/ground_truth_mapped.csv.")
def main(submission: Path, row_id_column: str, solution: Optional[Path]) -> None:
    """Compare submitted answers without executing the GenAI solution."""
    solution_path = solution or (
        Path(__file__).resolve().parents[1] / "Dataset" / "ground_truth" / "ground_truth_mapped.csv"
    )
    try:
        # Preserve leading zeroes and avoid interpreting empty strings as numbers.
        solution_df = pd.read_csv(solution_path, dtype=str, keep_default_na=False)
        submission_df = pd.read_csv(submission, dtype=str, keep_default_na=False)
        value = score(solution_df, submission_df, row_id_column)
    except (ValueError, OSError, pd.errors.ParserError) as error:
        click.echo(f"Invalid submission or reference: {error}", err=True)
        sys.exit(1)
    click.echo(f"Jaccard similarity score: {value:.4f}")


if __name__ == "__main__":
    main()
