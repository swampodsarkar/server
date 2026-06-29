#!/usr/bin/env python3

import click
import sys
from tabulate import tabulate
from .desco import DescoPrepaid
from . import __version__


def handle_api_error(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            click.echo(f"Error: {str(e)}", err=True)
            sys.exit(1)
    return wrapper


@click.group()
@click.version_option(version=__version__, prog_name="desco-cli")
def app():
    """A CLI tool for DESCO Prepaid electricity account management."""
    pass


@app.command(name="get-balance")
@click.option('--accountnumber', '-a', type=click.STRING, required=True, help="DESCO prepaid account number")
@handle_api_error
def get_balance(accountnumber):
    """Get current account balance and consumption data."""
    data = DescoPrepaid(accountnumber).get_balance()
    if data:
        click.echo(tabulate(data, tablefmt="simple"))
    else:
        click.echo("No balance data found.")


@app.command(name="get-customer-info")
@click.option('--accountnumber', '-a', type=click.STRING, required=True, help="DESCO prepaid account number")
@handle_api_error
def get_customer_info(accountnumber):
    """Get detailed customer and meter information."""
    data = DescoPrepaid(accountnumber).get_customer_info()
    if data:
        click.echo(tabulate(data, tablefmt="simple"))
    else:
        click.echo("No customer data found.")


@app.command(name="get-recharge-history")
@click.option('--accountnumber', '-a', type=click.STRING, required=True, help="DESCO prepaid account number")
@handle_api_error
def get_recharge_history(accountnumber):
    """Get recharge and payment history."""
    data, headers = DescoPrepaid(accountnumber).get_recharge_history()
    if data:
        click.echo(tabulate(data, headers=headers, tablefmt="simple"))
    else:
        click.echo("No recharge history found.")


@app.command(name="get-monthly-consumption")
@click.option('--accountnumber', '-a', type=click.STRING, required=True, help="DESCO prepaid account number")
@handle_api_error
def get_monthly_consumption(accountnumber):
    """Get monthly consumption history."""
    data, headers = DescoPrepaid(accountnumber).get_monthly_consumption()
    if data:
        click.echo(tabulate(data, headers=headers, tablefmt="simple"))
    else:
        click.echo("No consumption data found.")


if __name__ == "__main__":
    app()
