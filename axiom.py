import argparse
import sqlite3
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from rich.console import Console
from rich.table import Table
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'axiom_source.db')
console = Console()
def test_latency(m):
    s = time.time()
    try:
        req = urllib.request.Request(m[1], method='HEAD')
        with urllib.request.urlopen(req, timeout=3) as r:
            pass
        return m + (int((time.time() - s) * 1000),)
    except Exception:
        return m + (9999,)

def list_mirrors(cn=False, test=False):
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
    except sqlite3.Error as e:
        console.print(f"[bold red]Error: {e}[/bold red]")
        sys.exit(1)
    q = "SELECT name,base_url,location,protocols FROM mirrors WHERE status='active'"
    if cn:
        q += " AND location NOT LIKE '%海外%' AND location NOT LIKE '%全球%'"
    q += " ORDER BY name;"
    cur.execute(q)
    ms = cur.fetchall()
    conn.close()
    if not ms:
        console.print("[yellow]No mirrors found.[/yellow]")
        return
    if test:
        console.print("[cyan]Testing mirrors...[/cyan]")
        with ThreadPoolExecutor(max_workers=10) as ex:
            res = list(ex.map(test_latency, ms))
        res.sort(key=lambda x: x[4])
    else:
        res = [m + ("",) for m in ms]
    tbl = Table(title="Axiom Mirrors (China Only)" if cn else "Axiom Mirrors", title_style="bold cyan", show_header=True, header_style="bold magenta")
    tbl.add_column("Name", style="bold white", width=25)
    tbl.add_column("Location", style="dim", width=12)
    tbl.add_column("Agreement", style="green", width=20)
    tbl.add_column("Mirror address", style="blue underline", width=45)
    if test:
        tbl.add_column("Latency", style="bold yellow", justify="right")
    for r in res:
        n, u, l, p, lat = r
        if test:
            ls = "[red]Timeout[/red]" if lat == 9999 else f"{lat} ms"
            tbl.add_row(n, l, p, u, ls)
        else:
            tbl.add_row(n, l, p, u)
    console.print(tbl)

def search_symbols(keyword):
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
    except sqlite3.Error as e:
        console.print(f"[bold red]Error: {e}[/bold red]")
        sys.exit(1)
    
    q = "SELECT en_name, cn_name, latex, category, description FROM math_symbols WHERE en_name LIKE ? OR cn_name LIKE ? OR category LIKE ? OR latex LIKE ?"
    kw = f"%{keyword}%"
    cur.execute(q, (kw, kw, kw, kw))
    rows = cur.fetchall()
    conn.close()

    if not rows:
        console.print(f"[yellow]No symbols found for '{keyword}'.[/yellow]")
        return

    tbl = Table(title=f"Axiom Symbols: {keyword}", title_style="bold cyan", show_header=True, header_style="bold magenta")
    tbl.add_column("EN Name", style="bold white", width=20)
    tbl.add_column("CN Name", style="bold white", width=12)
    tbl.add_column("Category", style="dim", width=18)
    tbl.add_column("LaTeX Code", style="green", width=35)
    tbl.add_column("Description", style="white", width=25)

    for r in rows:
        tbl.add_row(r[0], r[1], r[3], r[2], r[4])
    
    console.print(tbl)

def main():
    p = argparse.ArgumentParser(description="AxiomOS Official Resource Tool.", add_help=True)
    sp = p.add_subparsers(dest="command", help="Available commands")
    
    mp = sp.add_parser("mirror", help="List Axiom mirrors")
    mp.add_argument("-cn", "--china", action="store_true", help="List only mirrors located in China")
    mp.add_argument("-t", "--test", action="store_true", help="Test the latency of mirrors")
    
    sym_p = sp.add_parser("sym", help="Search math symbols")
    sym_p.add_argument("keyword", type=str, help="Search keyword (e.g., integral, matrix)")

    args = p.parse_args()
    
    if args.command == "mirror":
        list_mirrors(cn=args.china, test=args.test)
    elif args.command == "sym":
        search_symbols(args.keyword)
    else:
        p.print_help()

if __name__ == "__main__":
    main()