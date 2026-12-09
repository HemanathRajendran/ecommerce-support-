from pathlib import Path
from threading import RLock
from openpyxl import Workbook, load_workbook
from mcp.server.fastmcp import FastMCP

mcp = FastMCP('Excel Store')
FILE = Path(__file__).parent / 'data' / 'store.xlsx'
lock = RLock()

def workbook():
    if not FILE.exists():
        FILE.parent.mkdir(exist_ok=True)
        w = Workbook()
        w.active.title = 'Products'
        for row in [('product','price'),('Headphones',1999),('Mouse',599),('Keyboard',1299)]:
            w.active.append(row)
        for name, rows in {
            'Cart': [('session','product','quantity','total')],
            'Orders': [('session','order_id','status'),('demo','ORD1001','Shipped')],
            'Tickets': [('session','ticket_id','issue','status')],
        }.items():
            s = w.create_sheet(name)
            for row in rows: s.append(row)
        w.save(FILE)
    return load_workbook(FILE)

@mcp.tool()
def add_to_cart(session: str, product: str, quantity: int = 1) -> str:
    if not 1 <= quantity <= 100: return 'Quantity must be 1 to 100.'
    with lock:
        w = workbook()
        for name, price in w['Products'].iter_rows(min_row=2, values_only=True):
            if name.casefold() == product.strip().casefold():
                w['Cart'].append([session,name,quantity,price*quantity]); w.save(FILE)
                return f'Added {quantity} x {name}. Total INR {price*quantity}.'
    return 'Product not found. Available: Headphones, Mouse, Keyboard.'

@mcp.tool()
def view_cart(session: str) -> str:
    with lock:
        rows = [f'{p}: {q} (INR {t})' for s,p,q,t in workbook()['Cart'].iter_rows(min_row=2,values_only=True) if s == session]
    return '\n'.join(rows) or 'Cart is empty.'

@mcp.tool()
def order_status(session: str, order_id: str) -> str:
    with lock:
        for s,o,status in workbook()['Orders'].iter_rows(min_row=2,values_only=True):
            if s == session and o.casefold() == order_id.casefold(): return f'{o}: {status}'
    return 'Order not found.'

@mcp.tool()
def record_ticket(session: str, ticket_id: str, issue: str, status: str) -> str:
    with lock:
        w = workbook(); w['Tickets'].append([session,ticket_id,issue,status]); w.save(FILE)
    return ticket_id

if __name__ == '__main__': mcp.run(transport='stdio')
