#!/usr/bin/env python3

import click
import sys
from tabulate import tabulate
from .nesco import NescoPrepaid
from . import __version__


def handle_api_error(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            click.echo(f"\U0000274c Error: {str(e)}", err=True)
            sys.exit(1)
    return wrapper


@click.group()
@click.version_option(version=__version__, prog_name="nesco-cli")
def app():
    """
    A CLI tool for NESCO Prepaid electricity account management.
    """
    pass


@app.command(name="get-balance")
@click.option(
    '--customernumber', '-c',
    type=click.INT,
    required=True,
    help="NESCO prepaid account number"
)
@handle_api_error
def get_balance(customernumber):
    """Get current account balance."""
    balance = NescoPrepaid(customernumber).get_balance()
    if balance:
        click.echo(balance)
    else:
        click.echo("No balance data found for this account.")


@app.command(name="get-customer-info")
@click.option(
    '--customernumber', '-c',
    type=click.INT,
    required=True,
    help="NESCO prepaid account number"
)
@handle_api_error
def get_customer_info(customernumber):
    """Get detailed customer and meter information."""
    data, headers = NescoPrepaid(customernumber).get_customer_info()
    if data:
        click.echo(tabulate(data, headers=headers, tablefmt="simple"))
    else:
        click.echo("No customer data found for this account.")


@app.command(name="get-recharge-history")
@click.option(
    '--customernumber', '-c',
    type=click.INT,
    required=True,
    help="NESCO prepaid account number"
)
@handle_api_error
def get_recharge_history(customernumber):
    """Get recharge and payment history."""
    data, headers = NescoPrepaid(customernumber).get_recharge_history()
    if data:
        click.echo(tabulate(data, headers=headers, tablefmt="simple"))
    else:
        click.echo("No recharge history found for this account.")


@app.command(name="get-monthly-consumption")
@click.option(
    '--customernumber', '-c',
    type=click.INT,
    required=True,
    help="NESCO prepaid account number"
)
@handle_api_error
def get_monthly_consumption(customernumber):
    """Get monthly consumption history."""
    data, headers = NescoPrepaid(customernumber).get_monthly_consumption()
    if data:
        click.echo(tabulate(data, headers=headers, tablefmt="simple"))
    else:
        click.echo("No consumption data found for this account.")


if __name__ == "__main__":
    app()
