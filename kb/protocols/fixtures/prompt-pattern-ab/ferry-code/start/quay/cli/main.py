"""Command line of the office: `python3 -m quay.cli.main jobs sun`."""
import argparse

from quay import app
from quay.core import scheduler


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('jobs', help='jobs of one day').add_argument('day', choices=scheduler.ALL_DAYS)
    commands.add_parser('run', help='run one job now').add_argument('name')
    given = parser.parse_args(arguments)
    app.start()
    if given.command == 'jobs':
        print('\n'.join(scheduler.due(given.day)))
    else:
        print(scheduler.run(given.name))


if __name__ == '__main__':
    main()
