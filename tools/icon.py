"""アイコンを書き出す（playwright が要る）"""
import os
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S='''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="100%" height="100%"><rect width="512" height="512" fill="#2B4C8C"/><rect x="96" y="112" width="320" height="236" rx="18" fill="#FFF9EA"/><rect x="114" y="130" width="284" height="200" rx="8" fill="none" stroke="#E0B95A" stroke-width="6"/><text x="256" y="262" text-anchor="middle" font-family="Helvetica,Arial" font-weight="800" font-size="118" fill="#2B4C8C">45</text><path d="M160 296h96" stroke="#C9CFDD" stroke-width="12" stroke-linecap="round"/><path d="M318 340l-22 92 42-22 42 22-22-92z" fill="#D9573B"/><circle cx="338" cy="318" r="56" fill="#F0B73E"/><path d="M312 319l19 19 34-40" stroke="#fff" stroke-width="15" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'''
with sync_playwright() as p:
    b=p.chromium.launch()
    for n in(180,192,512):
        g=b.new_page(viewport=dict(width=n,height=n));g.set_content(f"<body style='margin:0'>{S}</body>");g.screenshot(path=f"{R}/icon-{n}.png")
    b.close()
