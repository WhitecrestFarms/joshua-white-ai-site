"""Dependency-free static build. Only released recipe content enters _site."""
import argparse
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from pathlib import Path
import html
import json
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
EASTERN = ZoneInfo('America/New_York')
BASE = 'https://doitrightwithjoshuawhite.com'

def release_time(value):
    local = datetime.fromisoformat(value)
    if local.tzinfo is not None:
        raise ValueError('publishAt must be a local America/New_York datetime without an offset')
    aware = local.replace(tzinfo=EASTERN)
    if aware.astimezone(timezone.utc).astimezone(EASTERN).replace(tzinfo=None) != local:
        raise ValueError('publishAt falls in a nonexistent DST hour')
    if aware.utcoffset() != local.replace(tzinfo=EASTERN, fold=1).utcoffset():
        raise ValueError('publishAt falls in an ambiguous DST hour; choose another time')
    return aware

def build(now=None, output=None):
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError('Build time must include a UTC offset')
    out = output or ROOT / '_site'
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    # Preserve the existing static site, excluding source, tooling and future content.
    for path in ROOT.iterdir():
        if path.is_file() and path.suffix in {'.html', '.css', '.js', '.png', '.jpg', '.jpeg', '.svg', '.ico', '.txt', '.xml'} or path.name == 'CNAME':
            shutil.copy2(path, out / path.name)
    shutil.copytree(ROOT / 'downloads', out / 'downloads')
    (out / '.nojekyll').touch()
    recipes = []
    for path in sorted((ROOT / 'recipe-content').glob('*.json')):
        recipe = json.loads(path.read_text())
        assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', recipe['slug'])
        assert Path(recipe['card']).name == recipe['card']
        recipe['release'] = release_time(recipe['publishAt'])
        if recipe['release'] <= now:
            recipes.append(recipe)
    recipes.sort(key=lambda r: r['release'], reverse=True)
    assert len({r['slug'] for r in recipes}) == len(recipes)
    source = (ROOT / 'resources.html').read_text()
    header = source.split('<body>', 1)[1].split('<main>', 1)[0]
    footer = '<footer' + source.split('<footer', 1)[1].split('</footer>', 1)[0] + '</footer>'
    def absolute_links(text):
        return re.sub(r'(href|src)="(?!https?:|mailto:|tel:|/|#)([^"]+)"', r'\1="/\2"', text)
    def page(title, description, route, body, image='/joshua-headshot.jpg', schema=None):
        e = html.escape
        meta = f'<title>{e(title)} | Joshua White</title><meta name="description" content="{e(description)}"><link rel="canonical" href="{BASE}{route}">'
        for key, value in {'title': title, 'description': description, 'url': BASE+route, 'type': 'article' if schema else 'website', 'image': BASE+image, 'image:alt': title}.items():
            meta += f'<meta property="og:{key}" content="{e(value)}">'
        meta += '<meta name="twitter:card" content="summary_large_image">'
        for key, value in {'title':title,'description':description,'image':BASE+image}.items():
            meta += f'<meta name="twitter:{key}" content="{e(value)}">'
        if schema:
            meta += '<script type="application/ld+json">'+json.dumps(schema, ensure_ascii=False).replace('<','\\u003c')+'</script>'
        return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+meta+''.join(f'<link rel="stylesheet" href="/{s}.css">' for s in ['styles','custom','pages','recipes'])+'</head><body>'+absolute_links(header)+'<main class="recipe-shell">'+body+'</main>'+absolute_links(footer)+'<script src="/recipes.js" defer></script></body></html>'
    e = html.escape
    directory = out / 'recipes'
    directory.mkdir()
    cards = ''
    for r in recipes:
        route = '/recipes/'+r['slug']+'/'
        image = '/recipes/cards/'+r['card']
        (directory / 'cards').mkdir(exist_ok=True)
        shutil.copy2(ROOT / 'recipe-content/cards' / r['card'], out / image.lstrip('/'))
        date = r['release'].strftime('%B %d, %Y')
        cards += f'<article class="recipe-card" data-search="{e(" ".join([r["title"], r["description"], *r["ingredients"]]).lower())}" data-categories="{e(json.dumps(r["categories"]))}"><a href="{route}"><img src="{image}" alt="{e(r["title"])} original branded recipe card" loading="lazy"><div><p class="eyebrow">{e(" · ".join(r["categories"]))}</p><h2>{e(r["title"])}</h2><p>{e(r["description"])}</p><time datetime="{r["release"].isoformat()}">{date}</time></div></a></article>'
        ingredients = ''.join(f'<li><label><input type="checkbox"> <span>{e(i)}</span></label></li>' for i in r['ingredients'])
        steps = ''.join(f'<li><strong>{e(s["name"])}:</strong> {e(s["text"])}</li>' for s in r['instructions'])
        serving = ''.join(f'<li>{e(s)}</li>' for s in r['servingSuggestions'])
        body = f'<a class="page-back" href="/recipes/">← All recipes</a><p class="eyebrow">Right at Home Recipes · {date}</p><h1>{e(r["title"])}</h1><p class="recipe-intro">{e(r["description"])}</p><p>Courtesy of Your Local Realtor® · Joshua William White</p><div class="recipe-actions"><button class="btn btn-gold" id="print-recipe" type="button">Print recipe</button><a class="btn btn-light" download href="{image}">Download original recipe card</a></div><div class="recipe-layout"><div><h2>Ingredients</h2><ul class="ingredients">{ingredients}</ul><h2>Instructions</h2><ol class="recipe-steps">{steps}</ol><h2>Serve It With</h2><ul>{serving}</ul></div><aside class="original-card"><img src="{image}" alt="Original {e(r["title"])} recipe card with Joshua William White and Howard Hanna branding" width="1122" height="1402"></aside></div><p class="recipe-credit">Joshua William White · Lic. RE Salesperson · Howard Hanna Real Estate Services<br>C: 607-207-6969 | O: 607-936-4663 · joshuawhite@howardhanna.com<br>Your trusted real estate guide in NY &amp; PA.</p>'
        schema = {'@context':'https://schema.org','@type':'Recipe','name':r['title'],'description':r['description'],'image':[BASE+image],'author':{'@type':'Person','name':'Joshua William White'},'datePublished':r['release'].isoformat(),'recipeCategory':', '.join(r['categories']),'recipeIngredient':r['ingredients'],'recipeInstructions':[{'@type':'HowToStep',**s} for s in r['instructions']],'url':BASE+route}
        (directory / r['slug']).mkdir()
        (directory / r['slug'] / 'index.html').write_text(page(r['title'],r['description'],route,body,image,schema))
    options = ''.join(f'<option>{e(c)}</option>' for c in sorted({c for r in recipes for c in r['categories']}))
    body = '<p class="eyebrow">Do It Right, With Joshua White</p><h1>Right at Home Recipes</h1><p class="recipe-intro">Good food. Great memories. A place to call home.</p><p>Seasonal favorites and comforting classics to enjoy in the place you call home.</p>'
    if recipes:
        body += f'<div class="recipe-filters" hidden><label>Search recipes<input id="recipe-search" type="search" placeholder="Recipe or ingredient"></label><label>Category<select id="recipe-category"><option value="">All recipes</option>{options}</select></label></div><p id="recipe-results" role="status"></p><div class="recipe-grid">{cards}</div><p id="no-results" hidden>No recipes match. Try another ingredient or category.</p>'
    else:
        body += '<div class="page-card"><h2>Something delicious is on the way.</h2><p>Check back soon for our first Right at Home recipe.</p></div>'
    (directory / 'index.html').write_text(page('Right at Home Recipes','Seasonal favorites and comforting classics from Joshua White.','/recipes/',body))
    sitemap = (out / 'sitemap.xml').read_text()
    routes = ['/recipes/'] + ['/recipes/'+r['slug']+'/' for r in recipes]
    (out / 'sitemap.xml').write_text(sitemap.replace('</urlset>', ''.join(f'<url><loc>{BASE}{route}</loc></url>' for route in routes)+'</urlset>'))
    return recipes

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--now', help='Test clock only: ISO timestamp with offset')
    args = parser.parse_args()
    print(f'Built {len(build(datetime.fromisoformat(args.now) if args.now else None))} published recipes')
