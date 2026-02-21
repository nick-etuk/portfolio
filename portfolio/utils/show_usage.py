
def show_usage():
    usage = """
    Arguments:
    normal or no args   Fetch html, call APIs, generate next run_id.
    failed              Try again to parse failed runs. Does not fetch html.
    reload              Parse the last run_id. Does not fetch html.
    reload <run_id>     Parse the given run_id. Does not fetch html.
    report              Generate reports only. No fetching of html, no APIs calls.
    """
    print(usage)
