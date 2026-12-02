import pathlib
p = pathlib.Path('index.html')
t = p.read_text(encoding='utf-8', errors='ignore')
t = t.replace('position:fixed;top:70px;left:10px;z-index:101;', 'position:static;')
t = t.replace(
  'header{display:flex;justify-content:space-between;align-items:center;padding:14px 5%;background:#0a0d0a;position:sticky;top:0;z-index:10}',
  'header{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;padding:14px 5%;background:#0a0d0a;position:sticky;top:0;z-index:10}'
)
mobile = """
@media(max-width:700px){
  header{flex-direction:column;align-items:stretch}
  header .logo{text-align:center;width:100%}
  header nav{justify-content:center;width:100%}
  #menuBtn{order:-1;width:100%}
}
"""
if 'header{flex-direction:column' not in t:
    t = t.replace('</style>', mobile + '</style>', 1)
p.write_text(t, encoding='utf-8')
print('FIXED')
