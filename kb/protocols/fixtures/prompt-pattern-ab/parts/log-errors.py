"""Output of the job log: only the lines that need attention."""


def show(lines):
    for line in lines:
        if ' INFO ' not in line:
            print(line)
