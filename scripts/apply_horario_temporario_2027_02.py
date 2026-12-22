#!/usr/bin/env python3
"""Horário temporário 22/12/2026–21/02/2027: todos os dias 8h–20h45. Reverter o PR em 22/02/2027."""
import re, json, pathlib, sys
ROOT = pathlib.Path(sys.argv[1])
SKIP = ('.git/', '_backups', 'archive', '_audit_reports', '_site')

def cap(rep, m, text):
    pre = text[:m.start()].rstrip()
    lower = bool(pre) and pre[-1].isalpha()
    return rep[0].lower() + rep[1:] if lower else rep[0].upper() + rep[1:]

MAIN = [
 (r'[Dd]e segunda a sexta das 8h30 às 20h45 e nos fins de semana das 7h45 às 20h45',
  'Todos os dias das 8h às 20h45 até 21/02/2027 (a partir de 22/02: de segunda a sexta das 8h30 às 20h45 e nos fins de semana das 7h45 às 20h45)'),
 (r'Monday to Friday from 8:30 AM to 8:45 PM and on weekends from 7:45 AM to 8:45 PM',
  'Every day from 8:00 AM to 8:45 PM until February 21, 2027 (from February 22: Monday to Friday from 8:30 AM to 8:45 PM and on weekends from 7:45 AM to 8:45 PM)'),
 (r'[Dd]e lunes a viernes de 8:30 a 20:45 y los fines de semana de 7:45 a 20:45',
  'Todos los días de 8:00 a 20:45 hasta el 21/02/2027 (desde el 22/02: de lunes a viernes de 8:30 a 20:45 y los fines de semana de 7:45 a 20:45)'),
]
SIMPLE = [
 ('8h30–11h30 (fds desde 7h45)', '8h–11h30 (todos os dias até 21/02)'),
 ('8:30–11:30 AM (weekends from 7:45)', '8:00–11:30 AM (daily until Feb 21)'),
 ('8:30–11:30 (fin de semana desde las 7:45)', '8:00–11:30 (todos los días hasta el 21/02)'),
 ('(opens 8:30 AM; 7:45 AM on weekends)', '(opens 8:00 AM every day until February 21, 2027)'),
 ('(abre a las 8:30; 7:45 los fines de semana)', '(abre a las 8:00 todos los días hasta el 21/02/2027)'),
 ('(abre às 8h30; 7h45 nos fins de semana)', '(abre às 8h todos os dias até 21/02/2027)'),
 ('Café da manhã das 8h30 (7h45 nos fins de semana) às 11h30', 'Café da manhã das 8h às 11h30 todos os dias até 21/02/2027 (depois, das 8h30; 7h45 nos fins de semana)'),
 ('Breakfast 8:30 AM (7:45 AM on weekends) to 11:30 AM', 'Breakfast 8:00 AM to 11:30 AM every day until February 21, 2027 (then from 8:30 AM; 7:45 AM on weekends)'),
 ('Desayuno de 8:30 (7:45 los fines de semana) a 11:30', 'Desayuno de 8:00 a 11:30 todos los días hasta el 21/02/2027 (después, desde las 8:30; 7:45 los fines de semana)'),
 (': 8h30 (7h45 nos fins de semana) às 11h30, à la carte', ': 8h às 11h30 até 21/02/2027 (depois 8h30; 7h45 nos fins de semana), à la carte'),
 (': 8:30 AM (7:45 AM on weekends) to 11:30 AM, à la carte', ': 8:00 to 11:30 AM until February 21, 2027 (then 8:30 AM; 7:45 AM on weekends), à la carte'),
 (': de 8:30 (7:45 los fines de semana) a 11:30, a la carta', ': de 8:00 a 11:30 hasta el 21/02/2027 (después 8:30; 7:45 los fines de semana), a la carta'),
]
SIMPLE += [
 ('Aberto todos os dias · 8h30–21h', 'Aberto todos os dias · 8h–20h45 (até 21/02)'),
 ('Open every day · 8:30 AM–9:00 PM', 'Open every day · 8 AM–8:45 PM (until Feb 21)'),
 ('Abierto todos los días · 8:30–21:00', 'Abierto todos los días · 8:00–20:45 (hasta el 21/02)'),
 ('Aberto todos os dias · 8h30 – 21h', 'Aberto todos os dias · 8h – 20h45 (até 21/02)'),
 ('Open daily · 8:30am – 9pm', 'Open daily · 8am – 8:45pm (until Feb 21)'),
 ('Abierto todos los días · 8:30 – 21:00', 'Abierto todos los días · 8:00 – 20:45 (hasta el 21/02)'),
 ('8:30 AM–8:45 PM (weekends from 7:45 AM)', '8:00 AM–8:45 PM (daily until Feb 21)'),
 ('8:30–20:45 (fin de semana desde las 7:45)', '8:00–20:45 (todos los días hasta el 21/02)'),
 ('8h30–20h45 (fds desde 7h45)', '8h–20h45 (todos os dias até 21/02)'),
 ('das 8h30 (7h45 nos fins de semana) às', 'das 8h (todos os dias até 21/02) às'),
 ('Das 8h30 (7h45 nos fins de semana) às', 'Das 8h (todos os dias até 21/02) às'),
 ('seg–sex 8h30–20h45 · sáb–dom 7h45–20h45', 'todos os dias 8h–20h45 até 21/02'),
 ('Seg–sex 8h30–20h45; sáb–dom 7h45–20h45', 'Todos os dias 8h–20h45 até 21/02'),
 ('Seg–sex 8h30–20h45 · sáb–dom 7h45–20h45', 'Todos os dias 8h–20h45 até 21/02'),
 ('Seg–sex 8h30–11h30 · sáb–dom 7h45–11h30', 'Todos os dias 8h–11h30 até 21/02'),
 ('abre 8h30 (fds 7h45)', 'abre 8h (até 21/02)'),
 ('abre às 8h30 todos os dias', 'abre às 8h todos os dias até 21/02/2027'),
 ('a partir das 8h30', 'a partir das 8h (até 21/02/2027)'),
 ('a partir das 08h30', 'a partir das 8h (até 21/02/2027)'),
 ('todos os dias das 08h30 às 21h00', 'todos os dias das 8h às 20h45 até 21/02/2027'),
 ('Horário geral do restaurante: 8h30 às 21h.', 'Horário geral do restaurante: 8h às 20h45 até 21/02/2027.'),
 ('Café da manhã: 8h30 às 11h30', 'Café da manhã: 8h às 11h30 (até 21/02/2027)'),
 ('todos os dias das 8h30 às 11h30', 'todos os dias das 8h às 11h30 (até 21/02/2027)'),
]
SIMPLE += [
 ('Mon–Fri 8:30–11:30 AM · Sat–Sun 7:45–11:30 AM', 'Daily 8:00–11:30 AM until Feb 21'),
 ('Mon–Fri 8:30 AM–8:45 PM · Sat–Sun 7:45 AM–8:45 PM', 'Daily 8:00 AM–8:45 PM until Feb 21'),
 ('Mon–Fri 8:30 AM–8:45 PM; Sat–Sun 7:45 AM–8:45 PM', 'Daily 8:00 AM–8:45 PM until Feb 21'),
 ('Lun–vie 8:30–11:30 · sáb–dom 7:45–11:30', 'Todos los días 8:00–11:30 hasta el 21/02'),
 ('Lun–vie 8:30–20:45 · sáb–dom 7:45–20:45', 'Todos los días 8:00–20:45 hasta el 21/02'),
 ('Lun–vie 8:30–20:45; sáb–dom 7:45–20:45', 'Todos los días 8:00–20:45 hasta el 21/02'),
]
SIMPLE += [('Embaixada Carioca, 8:30 AM (7:45 AM on weekends) to 8:45 PM', 'Embaixada Carioca, 8:00 AM to 8:45 PM (daily until Feb 21)'), ('Embaixada Carioca, de 8:30 (7:45 los fines de semana) a 20:45', 'Embaixada Carioca, de 8:00 a 20:45 (todos los días hasta el 21/02)'), ('8:30 AM (7:45 AM on weekends) to 11:30 AM', '8:00 to 11:30 AM (daily until Feb 21)'), ('de 8:30 (7:45 los fines de semana) a 11:30', 'de 8:00 a 11:30 (todos los días hasta el 21/02)'), ('opens 8:30 AM (7:45 AM weekends)', 'opens 8:00 AM (daily until Feb 21)')]
SPECIAL = [{'@type':'OpeningHoursSpecification','dayOfWeek':['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'],
            'opens':'08:00','closes':'20:45','validFrom':'2026-12-22','validThrough':'2027-02-21'}]
JSONLD = re.compile(r'(<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>)(.*?)(</script>)', re.I | re.S)

def add_special(node):
    changed = False
    if isinstance(node, dict):
        t = node.get('@type', []); types = [t] if isinstance(t, str) else t
        if 'openingHoursSpecification' in node and any(x in types for x in ('Restaurant','LocalBusiness','FoodEstablishment','CafeOrCoffeeShop','BarOrPub')):
            if node.get('specialOpeningHoursSpecification') != SPECIAL:
                node['specialOpeningHoursSpecification'] = SPECIAL; changed = True
        for v in node.values(): changed |= add_special(v)
    elif isinstance(node, list):
        for v in node: changed |= add_special(v)
    return changed

def jsonld(text):
    def rep(m):
        raw = m[2]
        try: payload = json.loads(raw)
        except Exception: return m[0]
        if not add_special(payload): return m[0]
        lead = raw[:len(raw)-len(raw.lstrip())]; trail = raw[len(raw.rstrip()):]
        return m[1] + lead + json.dumps(payload, ensure_ascii=False, indent=2 if '\n' in raw else None, separators=None if '\n' in raw else (',', ':')) + trail + m[3]
    return JSONLD.sub(rep, text)

changed = []
for f in ROOT.rglob('*'):
    s = str(f.relative_to(ROOT))
    if not f.is_file() or any(x in s for x in SKIP) or f.suffix not in ('.html', '.txt', '.md', '.py'): continue
    if s.startswith('docs/') or (s.startswith('scripts/') and s != 'scripts/refresh_menu_highlights.py'): continue
    old = f.read_text(encoding='utf-8'); new = old
    for pat, rep in MAIN:
        new = re.sub(pat, lambda m, rep=rep, t=new: cap(rep, m, t), new)
    for a, b in SIMPLE: new = new.replace(a, b)
    if f.suffix == '.html': new = jsonld(new)
    if new != old: f.write_text(new, encoding='utf-8'); changed.append(s)
print(len(changed), 'arquivos'); print('\n'.join(sorted(changed)))
