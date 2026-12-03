from pathlib import Path
import html, re, json
from xml.etree import ElementTree as ET
ROOT=Path('site'); HOST='https://buildcalc-be5.pages.dev'; LANGS=['en','es','fr','de','pt']; names=['English','Español','Français','Deutsch','Português']
def t(*a):return dict(zip(LANGS,a))
def esc(s):return html.escape(str(s),quote=True)
def url(l,slug=''):return '/'+('' if l=='en' else l+'/')+(slug+'/' if slug else '')
def link(l,slug,label):return f'<a href="{url(l,slug)}">{esc(label)}</a>'
def put(l,slug,s):
 p=ROOT/url(l,slug).strip('/');p.mkdir(parents=True,exist_ok=True);(p/'index.html').write_text(s)
N=t('Calculators','Calculadoras','Calculateurs','Rechner','Calculadoras')
P=t('Project planning','Planificar reformas','Planification','Projektplanung','Planeamento')
G=t('Renovation guides','Guías de reformas','Guides de rénovation','Renovierungsratgeber','Guias de renovação')
HOME=t('Home','Inicio','Accueil','Startseite','Início')
OPEN=t('Open tool →','Abrir herramienta →','Ouvrir →','Öffnen →','Abrir →')
CALC=t('Calculate →','Calcular →','Calculer →','Berechnen →','Calcular →')
INVALID=t('Check the inputs: non-negative values, positive dimensions and valid roll or pack sizes.','Revisa los datos: valores no negativos, dimensiones positivas y formatos válidos.','Vérifiez les valeurs positives et les formats.','Werte, Maße und Packungsgrößen prüfen.','Verifique valores não negativos e formatos válidos.')
CURRENCY=t('Currency','Moneda','Devise','Währung','Moeda')
EXAMPLE=t('Worked example (illustrative, not a quote)','Ejemplo calculado (ilustrativo, no presupuesto real)','Exemple calculé (illustratif, pas un devis)','Rechenbeispiel (illustrativ, kein Angebot)','Exemplo calculado (ilustrativo, não um orçamento)')
METHOD=t('How the calculation works','Cómo funciona el cálculo','Méthode de calcul','Berechnungsmethode','Método de cálculo')
CHECK=t('Before ordering','Antes de comprar','Avant de commander','Vor der Bestellung','Antes de comprar')
RELATED=t('Related tools','Herramientas relacionadas','Outils associés','Verwandte Rechner','Ferramentas relacionadas')
LNG=t('Language','Idioma','Langue','Sprache','Idioma')
old=[
 ('paint',t('Paint','Pintura','Peinture','Farbe','Pintura')),('tiles',t('Tiles','Azulejos','Carrelage','Fliesen','Azulejos')),('concrete',t('Concrete','Hormigón','Béton','Beton','Betão')),('flooring',t('Flooring','Suelos','Sols','Bodenbeläge','Pavimento')),('bricks',t('Bricks','Ladrillos','Briques','Ziegel','Tijolos')),('renovation',t('Renovation budget','Presupuesto de reforma','Budget rénovation','Renovierungsbudget','Orçamento de reforma')),('insulation',t('Insulation','Aislamiento','Isolation','Dämmung','Isolamento')),('drywall',t('Drywall','Placas de yeso','Plaques de plâtre','Gipskarton','Placas de gesso'))]
# Input key, default, min, max, localized human-readable label.
def f(k,v,minv,maxv,labels):return (k,v,minv,maxv,labels)
def result(unit,labels):return (unit,labels)
def tool(slug,name,desc,fields,outputs,method,example,check,rel,icon):return dict(slug=slug,name=name,desc=desc,fields=fields,outputs=outputs,method=method,example=example,check=check,rel=rel,icon=icon)
W=t('Waste (%)','Desperdicio (%)','Pertes (%)','Verschnitt (%)','Desperdício (%)')
PRICE=t('Price per pack','Precio por paquete','Prix par colis','Preis pro Packung','Preço por embalagem')
COST=t('Material cost','Coste de material','Coût du matériau','Materialkosten','Custo do material')
AREA=t('Net area (m²)','Área neta (m²)','Surface nette (m²)','Nettofläche (m²)','Área líquida (m²)')
tools=[
tool('wallpaper',t('Wallpaper roll calculator','Calculadora de rollos de papel pintado','Calculateur de rouleaux de papier peint','Tapetenrollen-Rechner','Calculadora de rolos de papel de parede'),t('Calculate strips, repeat-adjusted cut lengths and whole rolls.','Calcula tiras, largo de corte según el dibujo y rollos completos.','Calculez lés, raccord et rouleaux.','Bahnen, Rapport und ganze Rollen berechnen.','Calcule tiras, repetição e rolos completos.'),[
f('width',12,.01,10000,t('Total wall width (m)','Anchura total de paredes (m)','Largeur totale des murs (m)','Gesamte Wandbreite (m)','Largura total das paredes (m)')),f('height',2.5,.01,100,t('Wall height (m)','Altura de pared (m)','Hauteur (m)','Wandhöhe (m)','Altura da parede (m)')),f('trim',10,0,100,t('Extra trimming per strip (cm)','Margen por tira (cm)','Marge par lé (cm)','Zugabe je Bahn (cm)','Margem por tira (cm)')),f('repeat',53,0,200,t('Straight pattern repeat (cm; 0 = none)','Repetición recta del dibujo (cm; 0 = sin)','Raccord droit (cm ; 0 = aucun)','Gerader Rapport (cm; 0 = ohne)','Repetição reta (cm; 0 = nenhuma)')),f('rollWidth',.53,.01,100,t('Roll width (m)','Anchura del rollo (m)','Largeur du rouleau (m)','Rollenbreite (m)','Largura do rolo (m)')),f('rollLength',10.05,.01,1000,t('Roll length (m)','Longitud del rollo (m)','Longueur du rouleau (m)','Rollenlänge (m)','Comprimento do rolo (m)')),f('price',30,0,1e8,t('Price per roll','Precio por rollo','Prix par rouleau','Preis je Rolle','Preço por rolo'))],
[result('',t('Strips needed','Tiras necesarias','Lés nécessaires','Benötigte Bahnen','Tiras necessárias')),result('m',t('Cut length','Largo de corte','Longueur de coupe','Schnittlänge','Comprimento de corte')),result('',t('Strips per roll','Tiras por rollo','Lés par rouleau','Bahnen je Rolle','Tiras por rolo')),result('',t('Whole rolls','Rollos completos','Rouleaux entiers','Ganze Rollen','Rolos completos')),result('money',COST)],
t('Round wall width ÷ roll width up to whole strips. Add trimming to height and, for a straight-match pattern, round cut length up to the next full repeat. Strips per roll = floor(roll length ÷ cut length); rolls = ceil(strips ÷ strips per roll).','Redondea anchura ÷ ancho del rollo a tiras enteras. Suma el margen a la altura y, si el dibujo es de encaje recto, redondea el corte al siguiente múltiplo completo de repetición. Rollos = redondeo superior de tiras ÷ tiras por rollo.','Arrondissez largeur ÷ largeur du rouleau au supérieur. Ajoutez la marge, puis arrondissez la coupe au multiple du raccord. Divisez le rouleau par la coupe (entier inférieur), puis calculez les rouleaux entiers.','Wandbreite durch Rollenbreite aufrunden. Höhe plus Zugabe auf den nächsten Rapport aufrunden. Rollenlänge durch Schnittlänge abrunden; Bahnen durch Bahnen je Rolle aufrunden.','Arredonde largura ÷ largura do rolo para cima. Some margem e arredonde o corte ao múltiplo da repetição. Divida comprimento do rolo pelo corte para baixo e calcule rolos inteiros.'),
t('12 m wall, 2.5 m height, 10 cm trimming and 53 cm repeat: 23 strips at 2.65 m. A 10.05 m roll yields 3 strips; buy 8 rolls. At 30 each, cost is 240.','Pared de 12 m, altura 2,5 m, margen 10 cm y dibujo 53 cm: 23 tiras de 2,65 m. Rollo de 10,05 m: 3 tiras; compra 8 rollos. A 30 cada uno, 240.','12 m de mur, hauteur 2,5 m, marge 10 cm, raccord 53 cm : 23 lés de 2,65 m. 3 lés par rouleau de 10,05 m ; 8 rouleaux à 30 = 240.','12 m Wand, 2,5 m Höhe, 10 cm Zugabe, 53 cm Rapport: 23 Bahnen à 2,65 m; 3 Bahnen pro 10,05-m-Rolle; 8 Rollen à 30 = 240.','12 m de parede, 2,5 m de altura, 10 cm de margem e repetição 53 cm: 23 tiras de 2,65 m, 3 por rolo de 10,05 m; 8 rolos a 30 = 240.'),
t('Measure each wall separately if heights differ. Do not subtract openings unless you can reuse the cutoffs. Offset/drop matching and multiple patterns need a separate cutting plan; confirm batch numbers and supplier instructions.','Mide cada pared si hay distintas alturas. No restes huecos sin comprobar la reutilización de sobrantes. Los dibujos con salto o distintos estampados requieren un plan de corte específico; verifica lotes e instrucciones.','Mesurez séparément les murs de hauteurs différentes. Ne retranchez les ouvertures que si les chutes sont réutilisables. Les raccords sautés demandent un plan spécifique.','Wände mit unterschiedlichen Höhen separat messen. Öffnungen nur bei nutzbaren Resten abziehen. Versetzte Rapporte brauchen einen eigenen Zuschnittplan.','Meça separadamente paredes com alturas diferentes. Só desconte aberturas se as sobras forem reutilizáveis. Padrões desencontrados exigem plano próprio.'),['paint','renovation'],'▤'),
tool('skirting',t('Skirting board calculator','Calculadora de rodapiés','Calculateur de plinthes','Sockelleisten-Rechner','Calculadora de rodapés'),t('Measure perimeter, subtract doors and round up to board lengths.','Calcula perímetro, resta puertas y redondea a piezas enteras.','Mesurez le périmètre et les longueurs utiles.','Umfang abzüglich Türen und ganze Leisten.','Meça perímetro, portas e peças inteiras.'),[
f('perimeter',18,.01,10000,t('Total perimeter (m)','Perímetro total (m)','Périmètre total (m)','Gesamtumfang (m)','Perímetro total (m)')),f('openings',1.8,0,10000,t('Door widths / omitted lengths (m)','Puertas y tramos excluidos (m)','Portes et longueurs exclues (m)','Türen / ausgelassene Länge (m)','Portas / comprimentos excluídos (m)')),f('waste',10,0,100,W),f('piece',2.4,.01,100,t('Length per board (m)','Longitud por pieza (m)','Longueur par plinthe (m)','Länge je Leiste (m)','Comprimento por peça (m)')),f('price',12,0,1e8,t('Price per board','Precio por pieza','Prix par plinthe','Preis je Leiste','Preço por peça'))],
[result('m',t('Net run','Longitud neta','Longueur nette','Nettolänge','Comprimento líquido')),result('m',t('With waste','Con desperdicio','Avec pertes','Mit Verschnitt','Com desperdício')),result('',t('Boards','Piezas','Plinthes','Leisten','Peças')),result('m',t('Purchased length','Longitud comprada','Longueur achetée','Kauflänge','Comprimento comprado')),result('money',COST)],
t('Net run = total perimeter − omitted lengths. Multiply by (1 + waste/100), then round up the number of standard lengths.','Longitud neta = perímetro − tramos excluidos. Multiplica por (1 + desperdicio/100) y redondea al número superior de piezas.','Périmètre moins longueurs exclues, multiplier par (1 + pertes/100), arrondir le nombre de plinthes.','Umfang minus ausgelassene Längen × (1 + Verschnitt/100), Stückzahl aufrunden.','Perímetro menos troços excluídos × (1 + desperdício/100), arredonde para peças inteiras.'),
t('18 − 1.8 = 16.2 m; with 10% waste, 17.82 m. Eight 2.4 m boards cost 96 at 12 each.','18 − 1,8 = 16,2 m; con 10% de margen, 17,82 m. Ocho piezas de 2,4 m a 12 cuestan 96.','18 − 1,8 = 16,2 m ; avec 10 %, 17,82 m. 8 plinthes de 2,4 m à 12 = 96.','18 − 1,8 = 16,2 m; plus 10 % = 17,82 m. 8 Leisten à 2,4 m und 12 = 96.','18 − 1,8 = 16,2 m; com 10%, 17,82 m. 8 peças de 2,4 m a 12 = 96.'),
t('A total-length estimate is not a cutting diagram. Mark each wall segment, corners and joins; a long segment may need another board even if the total length fits.','La longitud total no es un despiece. Anota cada tramo, esquina y junta: un tramo largo puede exigir otra pieza aunque cuadren los metros totales.','Une longueur totale n’est pas un plan de coupe. Notez chaque segment et angle.','Die Gesamtlänge ersetzt keinen Zuschnittplan. Wandabschnitte, Ecken und Stöße notieren.','O total não é um plano de corte. Registe segmentos, cantos e juntas.'),['flooring','renovation'],'◫'),
tool('gravel',t('Gravel volume and bag calculator','Calculadora de grava y sacos','Calculateur de gravier et sacs','Kies- und Sackrechner','Calculadora de brita e sacos'),t('Convert rectangular area and depth to cubic metres, mass and whole bags.','Convierte superficie y profundidad en metros cúbicos, masa y sacos.','Convertissez surface et épaisseur en volume, masse et sacs.','Fläche und Dicke in Volumen, Masse und Säcke umrechnen.','Converta área e espessura em volume, massa e sacos.'),[
f('length',5,.01,10000,t('Length (m)','Largo (m)','Longueur (m)','Länge (m)','Comprimento (m)')),f('width',3,.01,10000,t('Width (m)','Ancho (m)','Largeur (m)','Breite (m)','Largura (m)')),f('depth',5,.01,100,t('Layer depth (cm)','Espesor (cm)','Épaisseur (cm)','Schichtdicke (cm)','Espessura (cm)')),f('waste',10,0,100,W),f('density',1600,.01,10000,t('Supplier bulk density (kg/m³)','Densidad aparente del proveedor (kg/m³)','Masse volumique en vrac (kg/m³)','Schüttdichte (kg/m³)','Densidade aparente (kg/m³)')),f('bag',25,.01,10000,t('Bag size (kg)','Saco (kg)','Sac (kg)','Sack (kg)','Saco (kg)')),f('price',5,0,1e8,PRICE)],
[result('m³',t('Required volume','Volumen necesario','Volume nécessaire','Benötigtes Volumen','Volume necessário')),result('kg',t('Estimated mass','Masa estimada','Masse estimée','Geschätzte Masse','Massa estimada')),result('',t('Whole bags','Sacos completos','Sacs entiers','Ganze Säcke','Sacos inteiros')),result('kg',t('Purchased mass','Masa comprada','Masse achetée','Kaufmasse','Massa comprada')),result('money',COST)],
t('Volume = length × width × depth in metres × allowance. Mass = volume × supplier bulk density. Round up mass ÷ bag size.','Volumen = largo × ancho × espesor en metros × margen. Masa = volumen × densidad aparente del proveedor. Redondea masa ÷ tamaño del saco.','Volume = longueur × largeur × épaisseur en mètres × marge. Masse = volume × masse volumique. Arrondissez les sacs au supérieur.','Volumen = Länge × Breite × Dicke in m × Zuschlag. Masse = Volumen × Schüttdichte. Säcke aufrunden.','Volume = comprimento × largura × espessura em metros × margem. Massa = volume × densidade. Arredonde sacos para cima.'),
t('5 × 3 × 0.05 × 1.10 = 0.825 m³. At an illustrative 1,600 kg/m³, 1,320 kg means 53 bags of 25 kg, costing 265 at 5 each.','5 × 3 × 0,05 × 1,10 = 0,825 m³. Con densidad ilustrativa 1.600 kg/m³, 1.320 kg requieren 53 sacos de 25 kg, a 5: 265.','5 × 3 × 0,05 × 1,10 = 0,825 m³. À 1 600 kg/m³ (exemple), 1 320 kg = 53 sacs de 25 kg, total 265.','5 × 3 × 0,05 × 1,10 = 0,825 m³. Beispiel mit 1.600 kg/m³: 1.320 kg = 53 Säcke à 25 kg, Kosten 265.','5 × 3 × 0,05 × 1,10 = 0,825 m³. Exemplo 1.600 kg/m³: 1.320 kg, 53 sacos de 25 kg a 5 = 265.'),
t('Density and settlement change with aggregate and moisture. Ask the supplier for loose/compacted density and delivery constraints; this tool does not prescribe a structural base or drainage design.','La densidad y el asentamiento dependen del árido y la humedad. Pide al proveedor densidad suelta/compactada y condiciones de entrega; no dimensiona bases estructurales ni drenaje.','La densité varie avec le granulat et l’humidité. Demandez la densité au fournisseur ; pas de dimensionnement structurel.','Schüttdichte und Setzung variieren. Lieferanten nach Dichte fragen; keine Tragwerks- oder Entwässerungsplanung.','Densidade e assentamento variam. Confirme com fornecedor; não dimensiona base estrutural nem drenagem.'),['concrete','renovation'],'▰'),
tool('tile-adhesive',t('Tile adhesive calculator','Calculadora de adhesivo para azulejos','Calculateur de colle à carrelage','Fliesenkleber-Rechner','Calculadora de cola para azulejos'),t('Estimate adhesive mass and whole bags from manufacturer consumption.','Estima kilos y sacos a partir del consumo del fabricante.','Estimez la masse et les sacs selon le fabricant.','Klebermenge und Säcke nach Herstellerverbrauch.','Estime massa e sacos segundo consumo do fabricante.'),[
f('area',24,.01,10000,AREA),f('rate',4,.01,100,t('Manufacturer consumption (kg/m²)','Consumo del fabricante (kg/m²)','Consommation fabricant (kg/m²)','Herstellerverbrauch (kg/m²)','Consumo do fabricante (kg/m²)')),f('waste',10,0,100,W),f('bag',25,.01,10000,t('Bag size (kg)','Saco (kg)','Sac (kg)','Sack (kg)','Saco (kg)')),f('price',19,0,1e8,PRICE)],
[result('kg',t('Required adhesive','Adhesivo necesario','Colle nécessaire','Benötigter Kleber','Cola necessária')),result('',t('Whole bags','Sacos completos','Sacs entiers','Ganze Säcke','Sacos inteiros')),result('kg',t('Purchased quantity','Cantidad comprada','Quantité achetée','Kaufmenge','Quantidade comprada')),result('money',COST)],
t('Required kg = net area × documented consumption × (1 + waste/100). Divide by bag size and round up.','Kg = área neta × consumo documentado × (1 + desperdicio/100). Divide entre tamaño del saco y redondea hacia arriba.','Kg = surface × consommation × (1 + pertes/100). Divisez par le poids du sac, arrondissez au supérieur.','kg = Fläche × Verbrauch × (1 + Verschnitt/100). Durch Sackgröße teilen, aufrunden.','Kg = área × consumo × (1 + desperdício/100). Divida pelo peso do saco e arredonde para cima.'),
t('24 m² × 4 × 1.10 = 105.6 kg. Five 25 kg bags cost 95 at 19 each.','24 m² × 4 × 1,10 = 105,6 kg. Cinco sacos de 25 kg a 19 cuestan 95.','24 m² × 4 × 1,10 = 105,6 kg. 5 sacs de 25 kg à 19 = 95.','24 m² × 4 × 1,10 = 105,6 kg. 5 Säcke à 25 kg zu 19 = 95.','24 m² × 4 × 1,10 = 105,6 kg. 5 sacos de 25 kg a 19 = 95.'),
t('The 4 kg/m² default is illustrative, not a universal rate. Check the product datasheet, tile size, substrate, trowel and application method. Do not choose adhesive or waterproofing from quantity alone.','El valor inicial de 4 kg/m² es ilustrativo. Consulta ficha técnica, formato de baldosa, soporte, llana y método. La cantidad no determina la idoneidad del adhesivo ni la impermeabilización.','4 kg/m² est un exemple. Vérifiez la fiche, le support, le carreau et la méthode. La quantité ne détermine pas le produit adapté.','4 kg/m² ist nur ein Beispiel. Datenblatt, Untergrund, Fliese und Auftrag prüfen. Menge bestimmt nicht die Eignung.','4 kg/m² é exemplo. Consulte ficha técnica, suporte, peça e aplicação. Quantidade não determina adequação.'),['tiles','renovation'],'▦')
]
projects=[('renovation-planner',t('Room-by-room planner','Planificador por habitaciones','Planificateur par pièce (EN)','Raumplaner (EN)','Planeador por divisão (EN)')),('project-budget',t('Itemised project budget','Presupuesto por partidas','Budget détaillé (EN)','Projektbudget (EN)','Orçamento detalhado (EN)')),('quote-comparison',t('Contractor quote comparison','Comparador de presupuestos de reforma','Comparateur de devis (EN)','Angebotsvergleich (EN)','Comparador de propostas (EN)'))]
def nav(l,slug='',available=LANGS):
 p=''.join(link(l if l in ['en','es'] else 'en',k,n[l]) for k,n in projects)
 c=''.join(link(l,k,n[l]) for k,n in old)+''.join(link(l,x['slug'],x['name'][l]) for x in tools)
 gl=link(l if l in ['en','es'] else 'en','guides',G[l]+(' (EN)' if l not in ['en','es'] else ''))
 return f'<nav class="bc-nav" aria-label="{esc(N[l])}"><details><summary>{N[l]}</summary><div class="bc-menu">{c}</div></details><details><summary>{P[l]}</summary><div class="bc-menu">{p}</div></details>{gl}</nav>'
def langlinks(l,slug='',available=LANGS):
 return '<nav class="language-links" aria-label="'+LNG[l]+'">'+ ' · '.join(f'<a href="{url(x,slug)}" lang="{x}" hreflang="{x}"'+(' aria-current="page"' if x==l else '')+f'>{names[LANGS.index(x)]}</a>' for x in available)+'</nav>'
def head(l,slug,title,desc,available=LANGS):
 canonical=HOST+url(l,slug)
 alt=''.join(f'<link rel="alternate" hreflang="{x}" href="{HOST+url(x,slug)}">' for x in available)+f'<link rel="alternate" hreflang="x-default" href="{HOST+url("en",slug)}">'
 return f'<!doctype html><html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="google-site-verification" content="vgr4swkWEp4TuCMp44hkgqN0ePCP_SUus3eub_D1yHg"><meta name="google-adsense-account" content="ca-pub-2189538164956745"><title>{esc(title)} | BuildCalc</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{canonical}">{alt}<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{canonical}"><meta name="theme-color" content="#a6d49f"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/style.css"><link rel="stylesheet" href="/extension.css"><script src="/google-setup.js"></script></head>'
def header(l,slug='',available=LANGS):
 return f'<header><a class="brand" href="{url(l)}"><span class="mark">▦</span> Build<span>Calc</span></a>{nav(l,slug,available)}<nav class="bc-nav bc-language"><details><summary>{names[LANGS.index(l)]}</summary><div class="bc-menu">{langlinks(l,slug,available).replace(" · ","")}</div></details></nav></header>'
def footer(l,slug='',available=LANGS):
 legal=t('Legal notice','Aviso legal','Mentions légales','Impressum','Aviso legal');priv=t('Privacy & cookies','Privacidad y cookies','Confidentialité','Datenschutz','Privacidade e cookies');contact=t('Contact','Contacto','Contact','Kontakt','Contacto')
 settings=t('Privacy settings','Preferencias de privacidad','Préférences','Datenschutzeinstellungen','Preferências'); return f'<footer><strong>BuildCalc · Field Notes</strong><nav><a href="{url(l)}">{HOME[l]}</a><a href="/privacy.html">{priv[l]}</a><a href="/legal.html">{legal[l]}</a><a href="mailto:franvidalmartinezz@gmail.com">{contact[l]}</a><button type="button" onclick="if(window.googlefc?.showRevocationMessage){{window.googlefc.callbackQueue.push(()=>window.googlefc.showRevocationMessage())}}else{{location.href=\'/privacy.html\'}}">{settings[l]}</button></nav>{langlinks(l,slug,available)}</footer><script src="/field-tools.js" defer></script></body></html>'
def currency(l):return f'<label>{CURRENCY[l]}<select id="bc-currency"><option>EUR</option><option>USD</option><option>GBP</option><option>CAD</option><option>AUD</option><option>CHF</option></select></label>'
def tile(l,x):return f'<a class="tile" href="{url(l,x["slug"])}"><span class="symbol" aria-hidden="true">{x["icon"]}</span><strong>{esc(x["name"][l])}</strong><small>{esc(x["desc"][l])}</small><span class="go">{CALC[l]}</span></a>'
def related(l,slugs):return '<div class="bc-linkline">'+''.join(link(l,k,n[l]) for k,n in old if k in slugs)+''.join(link(l,k,n[l]) for k,n in projects if k in slugs)+'</div>'
for l in LANGS:
 for x in tools:
  slug=x['slug'];title=x['name'][l];desc=x['desc'][l]
  inputs=''.join(f'<label>{esc(label[l])}<input type="number" data-key="{k}" value="{v}" min="{minv}" max="{maxv}" step="any" required></label>' for k,v,minv,maxv,label in x['fields'])
  outputs=''.join(f'<div class="result"><span>{esc(label[l])}</span><strong data-result="{unit}">—</strong></div>' for unit,label in x['outputs'])
  content=f'<section class="hero tool-hero"><div class="eyebrow">BUILDCALC / MATERIALS</div><h1>{esc(title)}</h1><p>{esc(desc)}</p></section><section class="panel" data-calc="{slug.replace("tile-","")}" data-invalid="{esc(INVALID[l])}"><div class="bc-utility"><div class="fields">{inputs}{currency(l)}</div><div class="results" aria-live="polite">{outputs}</div></div><p class="bc-error" hidden role="alert"></p></section><article class="bc-article"><h2>{METHOD[l]}</h2><p>{esc(x["method"][l])}</p><h2>{EXAMPLE[l]}</h2><p class="worked">{esc(x["example"][l])}</p><h2>{CHECK[l]}</h2><p>{esc(x["check"][l])}</p><h2>{RELATED[l]}</h2>{related(l,x["rel"])}</article>'
  put(l,slug,head(l,slug,title,desc)+f'<body>{header(l,slug)}<main>{content}</main>{footer(l,slug)}')
# Advanced workspaces, bilingual substantive workflows, no account or market-data assumptions.
for l in ['en','es']:
 es=l=='es'
 def q(a,b):return b if es else a
 words=dict(add=q('Add row','Añadir partida'),remove=q('Remove','Eliminar'),csv=q('Download CSV','Descargar CSV'),print=q('Print','Imprimir'),delete=q('Delete saved scenario','Borrar escenario guardado'),deleted=q('Saved scenario deleted.','Escenario guardado borrado.'),save=q('Save on this device','Guardar en este dispositivo'),load=q('Load saved scenario','Cargar escenario guardado'),saved=q('Scenario saved locally.','Escenario guardado localmente.'),loaded=q('Scenario loaded.','Escenario cargado.'),empty=q('No saved scenario.','No hay escenario guardado.'),unavailable=q('Local storage unavailable.','Almacenamiento local no disponible.'))
 def ctrl(a):return f'<button type="button" class="bc-button secondary" data-action="{a}">{words[a]}</button>'
 def row(cols,vals=None):
  vals=vals or ['']*len(cols);s='<tr>'
  for i,(k,label,typ,defval) in enumerate(cols):
   val=vals[i] if vals[i]!='' else defval
   s+=f'<td><input aria-label="{esc(label)}" data-col="{k}" type="{typ}" value="{esc(val)}"'+((' min="0" max="100" step="any"' if k=='tax' else ' min="0" max="100000000" step="any"') if typ=='number' else ' maxlength="100"')+'></td>'
  return s+f'<td data-row-total>—</td><td>{ctrl("remove")}</td></tr>'
 def kpis(labels):return '<div class="bc-kpis">'+''.join(f'<div class="bc-kpi"><small>{esc(lbl)}</small><strong data-result="money">—</strong></div>' for lbl in labels)+'</div>'
 for slug,kind in [('project-budget','budget'),('quote-comparison','quote')]:
  title=dict(projects)[slug][l]
  if kind=='budget':
   desc=q('Build an itemised renovation estimate: quantities, materials, labour, contingency and tax. Compare against your real quotes, then export the purchase budget.','Desglosa tu reforma por partidas: cantidades, materiales, mano de obra, imprevistos e impuestos. Contrasta presupuestos reales y exporta el cálculo.')
   cols=[('name',q('Work item / room','Partida / habitación'),'text',q('New item','Nueva partida')),('qty',q('Quantity','Cantidad'),'number',1),('price',q('Material per unit','Material por unidad'),'number',0),('labour',q('Total labour / other costs','Mano de obra / otros costes totales'),'number',0)]
   initial=[[q('Bathroom tiles','Azulejos del baño'),24,25,600],[q('Flooring','Pavimento'),35,21,500],[q('Painting','Pintura'),1,140,350]]
   sums=[q('Base budget','Presupuesto base'),q('Contingency','Imprevistos'),q('Tax','Impuesto'),q('Total planned cost','Coste total previsto')]
   extras=f'<label>{q("Contingency (%)","Imprevistos (%)")} <input type="number" id="bc-reserve" min="0" max="100" value="10" step="any"></label><label>{q("Applicable tax (%)","Impuesto aplicable (%)")} <input type="number" id="bc-tax" min="0" max="100" value="0" step="any"></label>'
   method=q('Each item equals quantity × material unit price + total labour and other costs. Sum items, apply a contingency percentage, then apply the chosen tax to that subtotal. Enter amounts consistently before tax and use one currency. Contingency is an envelope, not a certainty; tax may differ across lines. This is not a quotation or tax advice.','Cada partida = cantidad × precio unitario de material + mano de obra y otros costes totales. Suma las partidas, añade un porcentaje de imprevistos y aplica el impuesto elegido al subtotal. Introduce importes sin impuestos en una única moneda. La reserva no es gasto seguro; el impuesto puede variar por partida. No es un presupuesto profesional ni asesoramiento fiscal.')
   ex=q('The sample uses 24 × 25 + 600 = 1,200; 35 × 21 + 500 = 1,235; and 140 + 350 = 490. Base: 2,925. A 10% reserve is 292.50, giving 3,217.50 before tax. All figures are invented for demonstration.','El ejemplo usa 24 × 25 + 600 = 1.200; 35 × 21 + 500 = 1.235; y 140 + 350 = 490. Base: 2.925. Reserva del 10%: 292,50; total 3.217,50 antes de impuestos. Son importes ficticios para enseñar el cálculo.')
   checklist=q('Use separate lines for demolition, disposal, protection, delivery, fixtures and specialist work. Do not count the same labour twice. Enter quoted amounts, not average internet prices. Compare scenarios by saving or exporting before changing the numbers.','Separa demolición, retirada, protección, transporte, equipamiento y trabajos especializados. Evita duplicar mano de obra. Usa importes de ofertas reales, no promedios de internet. Guarda o exporta cada escenario antes de cambiar los valores.')
  else:
   desc=q('Compare contractors on the same scope, including excluded work and applicable tax. See the spread between normalised totals without pretending to rank quality.','Compara contratistas para el mismo alcance, incluyendo trabajos excluidos e impuestos. Calcula la diferencia entre ofertas normalizadas sin inventar valoraciones de calidad.')
   cols=[('name',q('Contractor / quote','Contratista / oferta'),'text',q('New quote','Nueva oferta')),('base',q('Quoted amount before tax','Oferta sin impuestos'),'number',0),('extras',q('Missing scope estimate','Estimación de partidas excluidas'),'number',0),('tax',q('Tax (%)','Impuesto (%)'),'number',0)]
   initial=[['A',6800,900,0],['B',7500,250,0],['C',8000,0,0]]
   sums=[q('Lowest comparable total','Menor total comparable'),q('Highest comparable total','Mayor total comparable'),q('Difference','Diferencia')]
   extras=''
   method=q('Normalised total = (quoted amount + your estimate for work excluded from that quote) × (1 + tax/100). The difference is the highest less the lowest. Use the same specifications and price basis. If excluded work is unknown, get a quote instead of entering zero.','Total normalizado = (importe ofertado + tu estimación de partidas excluidas) × (1 + impuesto/100). La diferencia es el mayor menos el menor. Utiliza especificaciones equivalentes y la misma base de precio. Si falta un coste, pide oferta en vez de introducir cero.')
   ex=q('A quotes 6,800 and excludes 900 of work: 7,700. B quotes 7,500 plus 250: 7,750. C includes all work at 8,000. The spread is 300 before tax. These are hypothetical amounts, not market rates.','A oferta 6.800 y excluye 900: 7.700. B oferta 7.500 más 250: 7.750. C incluye todo por 8.000. La diferencia antes de impuestos es 300. Importes ficticios, no tarifas de mercado.')
   checklist=q('Ask each contractor for a written scope, materials, exclusions, work schedule, payment milestones and references. Verify local licensing and insurance as relevant. A cheaper quote does not establish better value; compare warranties, quality and timing separately.','Pide alcance por escrito, materiales, exclusiones, calendario, hitos de pago y referencias. Comprueba habilitación y seguros cuando correspondan. Una oferta más barata no demuestra mejor calidad: compara garantías, acabados y plazos por separado.')
  total=q('Comparable total','Total comparable') if kind=='quote' else q('Line total','Total partida')
  headers=''.join(f'<th scope="col">{esc(label)}</th>' for _,label,_,_ in cols)+f'<th scope="col">{total}</th><th scope="col">{words["remove"]}</th>'
  attrs=' '.join(f'data-{k}="{esc(words[k])}"' for k in ['saved','loaded','empty','unavailable','deleted'])
  content=f'<section class="hero tool-hero"><div class="eyebrow">BUILDCALC / PROJECT DESK</div><h1>{title}</h1><p>{esc(desc)}</p></section><section class="panel" data-calc="{kind}" data-invalid="{esc(INVALID[l])}" {attrs}><div class="bc-controls">{currency(l)}{extras}</div>{kpis(sums)}<div class="bc-table-wrap"><table class="bc-table"><thead><tr>{headers}</tr></thead><tbody>{"".join(row(cols,v) for v in initial)}</tbody></table></div><template>{row(cols)}</template><div class="bc-controls">{ctrl("add")}{ctrl("csv")}{ctrl("print")}{ctrl("save")}{ctrl("load")}{ctrl("delete")}</div><p class="bc-error" hidden role="alert"></p><p class="bc-status" role="status"></p><p class="bc-note">{q("Example amounts are editable. Saving is optional and stays on this browser.","Los importes son ilustrativos y editables. El guardado es opcional y local a este navegador.")}</p></section><article class="bc-article"><h2>{METHOD[l]}</h2><p>{esc(method)}</p><h2>{EXAMPLE[l]}</h2><p class="worked">{esc(ex)}</p><h2>{CHECK[l]}</h2><p>{esc(checklist)}</p>'
  if kind=='quote':content+=f'<p class="source-note"><a href="https://consumer.ftc.gov/articles/how-avoid-home-improvement-scam" rel="noopener">{q("FTC consumer advice (United States; check local law)","Consejos al consumidor de la FTC (EE. UU.; consulta normativa local)")}</a></p>'
  content+=f'<h2>{RELATED[l]}</h2>{related(l,["renovation","renovation-planner","project-budget" if kind=="quote" else "quote-comparison"])}</article>'
  put(l,slug,head(l,slug,title,desc,['en','es'])+f'<body>{header(l,slug,["en","es"])}<main>{content}</main>{footer(l,slug,["en","es"])}')
guides=json.loads(Path('scripts/field_guides.json').read_text())
for l in ['en','es']:
 es=l=='es'; gtitle=G[l]; gdesc='Guías prácticas, ejemplos calculados y listas de comprobación para medir, comprar y preparar reformas.' if es else 'Practical renovation guides, worked examples and checklists to measure, purchase and plan your project.'
 cards=''
 for g in guides:
  x=g[l];slug='guides/'+g['slug']; title=x['title'];desc=x['desc']
  cards+=f'<a class="tile" href="{url(l,slug)}"><span class="symbol" aria-hidden="true">▤</span><strong>{esc(title)}</strong><small>{esc(desc)}</small><span class="go">{"Leer guía →" if es else "Read guide →"}</span></a>'
  body=f'<section class="hero tool-hero"><div class="eyebrow">BUILDCALC / FIELD NOTES</div><h1>{esc(title)}</h1><p>{esc(desc)}</p><small>{"Guía de cálculo y planificación · 3 diciembre 2026" if es else "Calculation and planning guide · 3 December 2026"}</small></section><article class="bc-article"><p>{link(l,"guides",G[l])}</p>'
  for title2,para in x['sections']: body+=f'<h2>{esc(title2)}</h2><p>{esc(para)}</p>'
  body+=f'<h2>{EXAMPLE[l]}</h2><p class="worked">{esc(x["example"])}</p><h2>{"Lista de comprobación" if es else "Project checklist"}</h2><ul>'+''.join(f'<li>{esc(y)}</li>' for y in x['check'])+'</ul>'
  body+=f'<h2>{"Preguntas frecuentes" if es else "Frequently asked questions"}</h2>'+''.join(f'<details><summary>{esc(a)}</summary><p>{esc(b)}</p></details>' for a,b in x['faq'])
  if 'source' in g:body+=f'<h2>{"Fuente y alcance" if es else "Source and scope"}</h2><p class="source-note"><a href="{g["source"]["url"]}" rel="noopener">{esc(g["source"][l])}</a></p>'
  body+=f'<h2>{RELATED[l]}</h2><div class="bc-linkline">'+''.join(link(l,k,dict(old+projects).get(k,next((z['name'] for z in tools if z['slug']==k),t(k,k,k,k,k)))[l]) for k in g['related'])+'</div></article>'
  put(l,slug,head(l,slug,title,desc,['en','es'])+f'<body>{header(l,slug,["en","es"])}<main>{body}</main>{footer(l,slug,["en","es"])}')
 content=f'<section class="hero tool-hero"><div class="eyebrow">BUILDCALC / FIELD NOTES</div><h1>{gtitle}</h1><p>{gdesc}</p></section><div class="cards">{cards}</div>'
 put(l,'guides',head(l,'guides',gtitle,gdesc,['en','es'])+f'<body>{header(l,"guides",["en","es"])}<main>{content}</main>{footer(l,"guides",["en","es"])}')
# Existing pages: preserve URLs and legacy calculation/consent code; enrich navigation and link discovery.
copy=t('12 material & budget calculators, plus 3 project workspaces. Measure, compare and plan before buying.','12 calculadoras de materiales y costes, más 3 herramientas de planificación. Mide, compara y planifica antes de comprar.','12 calculateurs de matériaux et coûts, plus 3 outils de planification. Mesurez, comparez et planifiez.','12 Material- und Kostenrechner plus 3 Planungswerkzeuge. Messen, vergleichen und planen.','12 calculadoras de materiais e custos, além de 3 ferramentas de planeamento. Meça, compare e planeie.')
headline=t('Measure twice. Build with confidence.','Mide dos veces. Reforma con confianza.','Mesurez deux fois. Rénovez sereinement.','Zweimal messen. Sicher planen.','Meça duas vezes. Renove com confiança.')
toolsheading=t('Find the right calculator','Encuentra tu calculadora','Trouvez le bon calculateur','Den passenden Rechner finden','Encontre a calculadora certa')
projectsheading=t('Plan your renovation','Planifica tu reforma','Planifiez votre rénovation','Renovierung planen','Planeie a sua renovação')
pdesc=[
 t('Combine room dimensions and paint/flooring quantities into one shopping list.','Combina medidas, pintura y suelo de varias estancias en una lista de compra.','Combinez mesures, peinture et sol dans une liste.','Raummaße, Farbe und Boden in einer Einkaufsliste.','Combine medidas, tinta e pavimento numa lista.'),
 t('Build the cost estimate line by line, including labour, reserve and tax. Export it as CSV.','Desglosa costes, mano de obra, imprevistos e impuestos. Exporta CSV.','Budget par poste, travail, réserve et taxe. Export CSV.','Kosten je Position, Arbeit, Reserve und Steuer. CSV-Export.','Custos por partida, trabalho, reserva e imposto. Exportação CSV.'),
 t('Normalise quotes by scope, excluded work and tax before choosing.','Normaliza ofertas por alcance, exclusiones e impuestos antes de elegir.','Comparez devis, montants exclus et taxes.','Angebote nach Umfang, Zusatzkosten und Steuer vergleichen.','Compare propostas, exclusões e impostos.')]
guide_teaser=t('Worked examples, checklists and practical decisions — not generic blog posts.','Ejemplos calculados, listas de comprobación y decisiones prácticas, no artículos de relleno.','Exemples et listes pratiques ; articles disponibles en anglais et espagnol.','Rechenbeispiele und Checklisten; Artikel auf Englisch und Spanisch.','Exemplos e listas práticas; artigos em inglês e espanhol.')
art_note=t('Illustrative floor plan · 5 × 4 m room = 20 m²','Plano ilustrativo · estancia de 5 × 4 m = 20 m²','Plan illustratif · pièce 5 × 4 m = 20 m²','Beispielgrundriss · Raum 5 × 4 m = 20 m²','Planta ilustrativa · divisão 5 × 4 m = 20 m²')
art_tag=t('MEASURE • PLAN • BUILD','MEDIR • PLANIFICAR • REFORMAR','MESURER • PLANIFIER • RÉNOVER','MESSEN • PLANEN • BAUEN','MEDIR • PLANEAR • CONSTRUIR')
art=f'''<svg viewBox="0 0 420 250" role="img" aria-label="5 m × 4 m = 20 m²" xmlns="http://www.w3.org/2000/svg">
<defs><pattern id="bc-grid" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M16 0H0v16" fill="none" stroke="#a6d49f" stroke-opacity=".12"/></pattern></defs>
<rect width="420" height="250" rx="10" fill="url(#bc-grid)"/>
<g fill="none" stroke="#a6d49f" stroke-width="2"><path d="M67 40h286v167H67V40Z" stroke-width="5"/><path d="M67 40h286M58 40v167" opacity=".65"/><path d="M67 20h286m-286-8v16m286-16v16M44 40v167m-8-167h16M36 207h16" stroke="#c59849"/><path d="M260 207h65" stroke="#522a27" stroke-width="8"/><path d="M260 207v-65a65 65 0 0 1 65 65" stroke="#c59849" stroke-dasharray="4 3"/>
<rect x="86" y="57" width="113" height="54" rx="7" fill="#9cb380" fill-opacity=".21"/><path d="M95 80h95M140 58v53" opacity=".8"/><rect x="258" y="61" width="76" height="52" rx="6" fill="#c59849" fill-opacity=".25" stroke="#c59849"/><rect x="122" y="151" width="78" height="31" rx="3" fill="#a6d49f" fill-opacity=".18"/></g>
<g font-family="system-ui" font-size="12" fill="#f8efdc" text-anchor="middle"><text x="210" y="15">5 m</text><text x="27" y="124" transform="rotate(-90 27 124)">4 m</text><text x="215" y="136" font-size="30" font-weight="750" fill="#a6d49f">20 m²</text></g><circle cx="351" cy="230" r="5" fill="#c73e1d"/><path d="M368 230h33" stroke="#c59849"/>
</svg>'''
# Replace old home blocks deterministically, retaining static tool cards and tracking code.
for l in LANGS:
 p=ROOT/url(l).strip('/')/'index.html';s=p.read_text()
 # idempotent regeneration: remove earlier inserted extension/nav and blocks if present
 if 'home-hero' not in s:
  s=re.sub(r'<section class="hero">.*?</section>',f'<section class="hero home-hero"><div><div class="eyebrow">BUILDCALC / FIELD NOTES</div><h1>{headline[l]}</h1><p>{copy[l]}</p><div class="hero-actions"><a class="primary" href="#tools">{N[l]} →</a><a class="bc-button secondary" href="#projects">{P[l]} →</a></div></div><div class="hero-art"><div class="art-tag">{art_tag[l]}</div>{art}<p>{art_note[l]}</p></div></section>',s,count=1)
  pr=f'<section class="bc-projects" id="projects"><div class="sectionhead"><h2>{projectsheading[l]}</h2><span>03</span></div><div class="bc-project-grid">'
  for i,(k,n) in enumerate(projects):
   pr+=f'<a class="bc-project-card" href="{url(l if l in ["en","es"] else "en",k)}"><small>0{i+1} / PROJECT DESK</small><h3>{n[l]}</h3><p>{pdesc[i][l]}</p><b>{OPEN[l]}</b></a>'
  pr+='</div></section>'
  s=re.sub(r'<section class="ws-feature".*?</section>',pr,s,count=1)
  s=re.sub(r'(<section id="tools"><div class="sectionhead"><h2>).*?(</h2><span>).*?(</span>)',lambda m:m[1]+toolsheading[l]+m[2]+'12'+m[3],s,count=1)
  i=s.index('</div></section>',s.index('<div class="cards">'));s=s[:i]+''.join(tile(l,x) for x in tools)+s[i:]
  gl=l if l in ['en','es'] else 'en'; block=f'<section class="bc-articles"><div class="sectionhead"><h2>{G[l]}</h2><a href="{url(gl,"guides")}">{G[l]}'+(' (EN)' if gl!=l else '')+' →</a></div><p>'+guide_teaser[l]+'</p><div class="cards">'
  if l in ['en','es']:
   for g in guides:
    x=g[l];block+=f'<a class="tile" href="{url(l,"guides/"+g["slug"])}"><span class="symbol" aria-hidden="true">▤</span><strong>{esc(x["title"])}</strong><small>{esc(x["desc"])}</small><span class="go">{"Leer guía →" if l=="es" else "Read guide →"}</span></a>'
  else:
   for g in guides[:4]:
    x=g['en'];block+=f'<a lang="en" class="tile" href="{url("en","guides/"+g["slug"])}"><span class="symbol" aria-hidden="true">▤</span><strong>{esc(x["title"])} (EN)</strong><small>{esc(x["desc"])}</small><span class="go">{OPEN[l]}</span></a>'
  block+='</div></section>'
  s=s.replace('<section class="about">',block+'<section class="about">',1)
  s=re.sub(r'(<meta name="description" content=")[^"]*(")',lambda m:m[1]+esc(copy[l])+m[2],s,count=1)
  s=re.sub(r'(<meta property="og:description" content=")[^"]*(")',lambda m:m[1]+esc(copy[l])+m[2],s,count=1)
  p.write_text(s)
# Existing localized 8 calculators and home: add static site navigation, contextual guides and new-tool links.
relmap={'paint':['paint-room-estimate','whole-home-renovation-plan'],'tiles':['bathroom-renovation-budget'],'concrete':['concrete-volume-bag-estimates'],'flooring':['flooring-waste'],'bricks':['whole-home-renovation-plan'],'renovation':['whole-home-renovation-plan','bathroom-renovation-budget','kitchen-renovation-budget','compare-contractor-quotes'],'insulation':['insulation-material-planning'],'drywall':['whole-home-renovation-plan']}
for l in LANGS:
 for slug in ['']+[k for k,_ in old]:
  p=ROOT/url(l,slug).strip('/')/'index.html';s=p.read_text()
  if '/extension.css' not in s:s=s.replace('</head>','<link rel="stylesheet" href="/extension.css"></head>')
  s=s.replace('content="#f6f4ee"','content="#a6d49f"')
  if 'class="bc-nav"' not in s:s=s.replace('</a><select id="language"',f'</a>{nav(l,slug)}<select id="language"',1)
  if '/field-tools.js' not in s:s=s.replace('</body>','<script src="/field-tools.js" defer></script></body>')
  if slug and 'bc-related' not in s:
   gl=l if l in ['en','es'] else 'en'; items=[]
   for g in guides:
    if g['slug'] in relmap[slug]:items.append((gl,'guides/'+g['slug'],g[gl]['title']+(' (EN)' if gl!=l else '')))
   for x in tools:
    if slug in x['rel']:items.append((l,x['slug'],x['name'][l]))
   for k,n in projects[1:]:items.append((gl,k,n[l]))
   block=f'<section class="bc-article bc-related"><h2>{RELATED[l]}</h2><div class="bc-linkline">'+''.join(link(l2,k,n) for l2,k,n in items)+'</div></section>'
   s=s.replace('</main>',block+'</main>',1)
  p.write_text(s)
# Preserve existing privacy, legal and planner, add palette and links.
for file in ['privacy.html','legal.html','404.html']:
 p=ROOT/file;s=p.read_text()
 if '/extension.css' not in s:
  s=s.replace('<main','<link rel="stylesheet" href="/extension.css"><main',1)
 p.write_text(s)
for l in ['en','es']:
 p=ROOT/url(l,'renovation-planner').strip('/')/'index.html';s=p.read_text()
 s=s.replace('<style>:root{--ink:#40382e;--accent:#a64d15;--tint:#f8ece0}</style>','')
 if '/google-setup.js' not in s:s=s.replace('</head>','<script src="/google-setup.js"></script></head>')
 if 'project-budget/' not in s:s=s.replace('</nav>',link(l,'project-budget',dict(projects)['project-budget'][l])+link(l,'quote-comparison',dict(projects)['quote-comparison'][l])+link(l,'guides',G[l])+'</nav>',1)
 # Existing inline SVG colors adapted to visual identity.
 s=s.replace('#d4cffc','#a6d49f').replace('#d4fac8','#c59849')
 p.write_text(s)
# Sitemap of all public canonical HTML pages (preserve existing URLs for GSC).
ns='http://www.sitemaps.org/schemas/sitemap/0.9'
found=set(re.findall(r'<loc>([^<]+)</loc>',(ROOT/'sitemap.xml').read_text()))
for p in ROOT.rglob('index.html'):
 found.add(HOST+'/'+str(p.parent.relative_to(ROOT)).replace('.','',1).strip('/')+('/' if p.parent!=ROOT else ''))
# Canonical root is /, no duplicate or invalid page.
for p in ['privacy.html','legal.html']:found.add(HOST+'/'+p)
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="'+ns+'">\n'+''.join('  <url><loc>'+esc(v)+'</loc></url>\n' for v in sorted(found))+'</urlset>\n')
