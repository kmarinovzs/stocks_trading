import click
from flask.cli import with_appcontext
from .seed_tickers import seed_tickers_from_csv

@click.command("seed-tickers")
@with_appcontext
def seed_tickers_command():
    seed_tickers_from_csv()


