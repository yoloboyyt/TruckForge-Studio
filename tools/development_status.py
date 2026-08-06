"""CLI for RC analysis/fix/build/status updates."""

import argparse

from app.developer_diagnostics import DeveloperDiagnosticsService


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("status", choices=("Idle", "Analysing", "Fixing", "Testing", "Building", "Complete"))
    parser.add_argument("--change")
    parser.add_argument("--next-step")
    parser.add_argument("--files", nargs="*", default=None)
    arguments = parser.parse_args()
    DeveloperDiagnosticsService.development_status(
        arguments.status, files=arguments.files, next_step=arguments.next_step
    )
    if arguments.change:
        DeveloperDiagnosticsService.change(arguments.change)


if __name__ == "__main__":
    main()
